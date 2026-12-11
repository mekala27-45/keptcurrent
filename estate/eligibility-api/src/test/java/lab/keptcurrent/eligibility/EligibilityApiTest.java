package lab.keptcurrent.eligibility;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

import org.hamcrest.Matchers;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class EligibilityApiTest {
    static final String REQUEST = """
            <eligibilityRequest><memberId>M100001</memberId><memberName>Test Member</memberName>
            <payerId>PAYER01</payerId><serviceType>30</serviceType></eligibilityRequest>""";

    @Autowired MockMvc mvc;
    @Autowired CoverageFeedReader feed;
    @Autowired RuleLoader rules;
    @Autowired TokenService tokens;
    @Autowired PayerClient payer;
    @Autowired EligibilityXmlReader reader;

    static String outsideFile(String name) throws Exception {
        Path file = Files.createTempFile(name, ".txt");
        Files.writeString(file, "outside-file-content", StandardCharsets.UTF_8);
        return file.toUri().toString();
    }

    @Test
    void eligibilityXmlIsReadIntoARequest() throws Exception {
        mvc.perform(post("/eligibility").contentType("application/xml").content(REQUEST))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.memberId").value("M100001"))
                .andExpect(jsonPath("$.serviceType").value("30"));
    }

    @Test
    void coverageFeedListsEveryMember() throws Exception {
        assertThat(feed.coveredMembers("<feed><member>M1</member><member>M2</member></feed>")).containsExactly("M1", "M2");
    }

    @Test
    void ruleFileLoadsIntoARule() {
        EligibilityRule rule = rules.loadRule(getClass().getResourceAsStream("/rules/office-visit.yaml"));
        assertThat(rule.isCovered()).isTrue();
        assertThat(rule.getCopayCents()).isEqualTo(2500);
    }

    @Test
    void uploadedRuleListLoadsAsPlainData() {
        String yaml = "- serviceType: '30'\n  covered: true\n- serviceType: '47'\n  covered: false\n";
        assertThat(rules.loadList(yaml)).hasSize(2);
    }

    @Test
    void plansAreListedForAMember() throws Exception {
        mvc.perform(get("/members/M100001/plans")).andExpect(jsonPath("$[0]").value("PLAN-GOLD"));
    }

    @Test
    void memberCardShowsTheName() throws Exception {
        mvc.perform(get("/members/M100001/card").param("name", "Pat Example"))
                .andExpect(content().string(Matchers.containsString("Pat Example")));
    }

    @Test
    void ruleTextIsServedByName() throws Exception {
        File dir = new File("target/test-rules");
        dir.mkdirs();
        Files.writeString(new File(dir, "dental.yaml").toPath(), "serviceType: '35'\n", StandardCharsets.UTF_8);
        mvc.perform(get("/rules/dental.yaml")).andExpect(content().string("serviceType: '35'\n"));
    }

    @Test
    void returnGoesToARelativePage() throws Exception {
        mvc.perform(get("/eligibility/return").param("to", "/members/M100001/plans"))
                .andExpect(redirectedUrl("/members/M100001/plans"));
    }

    @Test
    void fingerprintIsStableAndTraceIdsDiffer() throws Exception {
        assertThat(tokens.fingerprint("M1", "P1")).isEqualTo(tokens.fingerprint("M1", "P1"));
        assertThat(tokens.traceId()).isNotEqualTo(tokens.traceId());
    }

    @Test
    void payerHeaderCarriesAKey() {
        assertThat(payer.authorizationHeader()).startsWith("ApiKey ");
    }

    @Test
    void requestXmlDoesNotResolveExternalEntities() throws Exception {
        String xml = "<?xml version=\"1.0\"?><!DOCTYPE r [<!ENTITY ext SYSTEM \"" + outsideFile("ea01") + "\">]>"
                + "<eligibilityRequest><memberId>M1</memberId><memberName>&ext;</memberName></eligibilityRequest>";
        String name;
        try {
            name = reader.read(xml).memberName();
        } catch (Exception refused) {
            return;
        }
        assertThat(name).doesNotContain("outside-file-content");
    }

    @Test
    void uploadedYamlCannotBuildArbitraryTypes() {
        lab.keptcurrent.eligibility.practice.Marker.built = false;
        try {
            rules.loadUploaded("!!lab.keptcurrent.eligibility.practice.Marker {}\n");
        } catch (Exception refused) {
            // refusing the tag is a correct answer
        }
        assertThat(lab.keptcurrent.eligibility.practice.Marker.built).isFalse();
    }
}
