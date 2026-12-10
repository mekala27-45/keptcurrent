package lab.keptcurrent.claims.practice;

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import java.io.File;
import java.lang.reflect.Field;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.SecureRandom;
import java.util.Random;

import lab.keptcurrent.claims.AttachmentStore;
import lab.keptcurrent.claims.Claim;
import lab.keptcurrent.claims.ClaimController;
import lab.keptcurrent.claims.ClaimReference;
import lab.keptcurrent.claims.ClaimRepository;
import lab.keptcurrent.claims.DbSettings;
import lab.keptcurrent.claims.MemberKey;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

/** Practice checks. Each fails on main until the finding is fixed. Run with: mvn test -Dpractice */
@Tag("practice")
@SpringBootTest
@AutoConfigureMockMvc
class ClaimsPracticeTest {
    @Autowired MockMvc mvc;
    @Autowired ClaimRepository claims;
    @Autowired AttachmentStore attachments;
    @Autowired ClaimReference references;

    long seed(String member, String name) {
        return claims.insert(new Claim(0, references.next(), member, name, "PRV0100", new BigDecimal("1.00"), "RECEIVED"));
    }

    @Test
    void ci01_memberSearchTreatsInputAsAValue() {
        seed("M900001", "One");
        seed("M900002", "Two");
        assertThat(claims.findByMember("M900001' OR '1'='1")).isEmpty();
    }

    @Test
    void ci02_providerListRejectsASortColumnNotOnTheList() {
        seed("M900003", "Three");
        assertThrows(IllegalArgumentException.class, () -> claims.listForProvider("PRV0100", "no_such_column"));
    }

    @Test
    void ci03_searchLogLineCannotBeSplitByInput() throws Exception {
        try (CapturedLog log = CapturedLog.on(ClaimController.class)) {
            mvc.perform(get("/claims/search").param("member", "M900004\nINFO forged line"));
            assertThat(log.messages).isNotEmpty();
            assertThat(log.messages).noneMatch(m -> m.contains("\n") || m.contains("\r"));
        }
    }

    @Test
    void ci04_attachmentNameCannotLeaveTheFolder() throws Exception {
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
    void ci05_readingAttachmentsDoesNotLeakFileHandles() throws Exception {
        File dir = attachments.baseDir();
        dir.mkdirs();
        Files.write(new File(dir, "ci05.txt").toPath(), "x".getBytes(StandardCharsets.UTF_8));
        int before = new File("/proc/self/fd").list().length;
        for (int i = 0; i < 200; i++) {
            attachments.read("ci05.txt");
        }
        int after = new File("/proc/self/fd").list().length;
        assertThat(after - before).isLessThan(20);
    }

    @Test
    void ci06_databasePasswordComesFromTheEnvironment() {
        System.setProperty("claims.db.password", "set-by-ci06");
        try {
            assertThat(new DbSettings().password()).isEqualTo("set-by-ci06");
        } finally {
            System.clearProperty("claims.db.password");
        }
    }

    @Test
    void ci07_claimReferencesUseASecureRandomSource() throws Exception {
        boolean sawRandom = false;
        for (Field f : ClaimReference.class.getDeclaredFields()) {
            f.setAccessible(true);
            Object value = java.lang.reflect.Modifier.isStatic(f.getModifiers()) ? f.get(null) : f.get(references);
            if (value instanceof Random) {
                sawRandom = true;
                assertThat(value).isInstanceOf(SecureRandom.class);
            }
        }
        assertThat(sawRandom).as("ClaimReference keeps its random source in a field").isTrue();
    }

    @Test
    void ci08_memberKeyUsesAStrongDigest() {
        assertThat(MemberKey.hash("M900008")).hasSize(64);
    }

    @Test
    void ci09_errorsDoNotShowInternals() throws Exception {
        MvcResult result = mvc.perform(get("/claims/search")).andReturn();
        String body = result.getResponse().getContentAsString();
        assertThat(body).doesNotContain("Exception").doesNotContain("lab.keptcurrent").doesNotContain("\tat ");
    }

    @Test
    void ci10_summaryEncodesTheMemberName() throws Exception {
        long id = seed("M900010", "<b>Ann</b>");
        String body = mvc.perform(get("/claims/" + id + "/summary")).andReturn().getResponse().getContentAsString();
        assertThat(body).doesNotContain("<b>Ann</b>").contains("&lt;b&gt;Ann&lt;/b&gt;");
    }

    @Test
    void ci11_doneOnlyRedirectsWithinTheService() throws Exception {
        String location = mvc.perform(get("/claims/done").param("next", "https://elsewhere.example/landing"))
                .andReturn().getResponse().getHeader("Location");
        assertThat(location).doesNotStartWith("http").doesNotStartWith("//");
    }
}
