package lab.keptcurrent.claims;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.io.File;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.List;

import org.hamcrest.Matchers;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class ClaimsIntakeTest {
    @Autowired MockMvc mvc;
    @Autowired ClaimRepository claims;
    @Autowired AttachmentStore attachments;
    @Autowired ClaimReference references;

    long seed(String member, String name, String provider, String amount) {
        return claims.insert(new Claim(0, references.next(), member, name, provider, new BigDecimal(amount), "RECEIVED"));
    }

    @Test
    void submittedClaimGetsAReferenceAndReceivedStatus() throws Exception {
        mvc.perform(post("/claims").contentType(MediaType.APPLICATION_JSON)
                .content("{\"memberId\":\"M100001\",\"memberName\":\"Test Member\",\"providerId\":\"PRV0001\",\"amount\":125.50}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.claimRef", Matchers.startsWith("CLM-")))
                .andExpect(jsonPath("$.status").value("RECEIVED"));
    }

    @Test
    void searchReturnsOnlyThatMembersClaims() {
        seed("M200001", "Member One", "PRV0002", "10.00");
        seed("M200002", "Member Two", "PRV0002", "20.00");
        List<Claim> found = claims.findByMember("M200001");
        assertThat(found).extracting(Claim::getMemberId).containsOnly("M200001");
    }

    @Test
    void providerListSortsByAmountWhenAsked() {
        seed("M300001", "A", "PRV0003", "30.00");
        seed("M300002", "B", "PRV0003", "5.00");
        List<Claim> found = claims.listForProvider("PRV0003", "amount");
        assertThat(found).extracting(Claim::getAmount).isSortedAccordingTo(BigDecimal::compareTo);
    }

    @Test
    void attachmentIsReadFromTheAttachmentFolder() throws Exception {
        File dir = attachments.baseDir();
        dir.mkdirs();
        Files.write(new File(dir, "eob-1.txt").toPath(), "explanation of benefits".getBytes(StandardCharsets.UTF_8));
        assertThat(new String(attachments.read("eob-1.txt"), StandardCharsets.UTF_8)).isEqualTo("explanation of benefits");
    }

    @Test
    void summaryShowsTheMemberName() throws Exception {
        long id = seed("M400001", "Pat Example", "PRV0004", "40.00");
        mvc.perform(get("/claims/" + id + "/summary"))
                .andExpect(status().isOk())
                .andExpect(content().string(Matchers.containsString("Pat Example")));
    }

    @Test
    void doneRedirectsToARelativePage() throws Exception {
        mvc.perform(get("/claims/done").param("next", "/claims/7"))
                .andExpect(status().is3xxRedirection())
                .andExpect(header().string("Location", "/claims/7"));
    }

    @Test
    void memberKeyIsStableHex() {
        assertThat(MemberKey.hash("M500001")).isEqualTo(MemberKey.hash("M500001")).matches("[0-9a-f]+");
    }

    @Test
    void referencesLookLikeClaimReferences() {
        assertThat(references.next()).matches("CLM-[A-Z2-9]{10}");
    }

    @Test
    void memberSearchTreatsInputAsAValue() {
        seed("M900001", "One", "PRV0100", "1.00");
        seed("M900002", "Two", "PRV0100", "1.00");
        assertThat(claims.findByMember("M900001' OR '1'='1")).isEmpty();
    }

    @Test
    void attachmentNameCannotLeaveTheFolder() throws Exception {
        File dir = attachments.baseDir();
        dir.mkdirs();
        File outside = new File(dir.getParentFile(), "outside-ci04.txt");
        Files.write(outside.toPath(), "not an attachment".getBytes(StandardCharsets.UTF_8));
        byte[] read;
        try {
            read = attachments.read("../outside-ci04.txt");
        } catch (Exception refused) {
            return;
        }
        assertThat(new String(read, StandardCharsets.UTF_8)).isNotEqualTo("not an attachment");
    }

    @Test
    void loggedTextIsNotExpandedByLookups() {
        org.apache.logging.log4j.core.layout.PatternLayout layout =
                org.apache.logging.log4j.core.layout.PatternLayout.newBuilder().withPattern("%m").build();
        org.apache.logging.log4j.core.LogEvent event = org.apache.logging.log4j.core.impl.Log4jLogEvent.newBuilder()
                .setMessage(new org.apache.logging.log4j.message.SimpleMessage("ref ${java:version}")).build();
        assertThat(layout.toSerializable(event)).isEqualTo("ref ${java:version}");
    }

    @Test
    void snakeyamlIsNotOnTheClasspath() {
        org.junit.jupiter.api.Assertions.assertThrows(ClassNotFoundException.class,
                () -> Class.forName("org.yaml.snakeyaml.Yaml"));
    }
}
