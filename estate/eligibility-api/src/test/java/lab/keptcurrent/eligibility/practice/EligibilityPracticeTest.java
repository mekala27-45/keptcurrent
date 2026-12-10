package lab.keptcurrent.eligibility.practice;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import java.io.File;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import lab.keptcurrent.eligibility.CoverageFeedReader;
import lab.keptcurrent.eligibility.EligibilityController;
import lab.keptcurrent.eligibility.EligibilityXmlReader;
import lab.keptcurrent.eligibility.MemberLookup;
import lab.keptcurrent.eligibility.PayerClient;
import lab.keptcurrent.eligibility.RuleLoader;
import lab.keptcurrent.eligibility.TokenService;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

/** Practice checks. Each fails on main until the finding is fixed. Run with: mvn test -Dpractice */
@Tag("practice")
@SpringBootTest
@AutoConfigureMockMvc
class EligibilityPracticeTest {
    @Autowired MockMvc mvc;
    @Autowired EligibilityXmlReader reader;
    @Autowired CoverageFeedReader feed;
    @Autowired RuleLoader rules;
    @Autowired TokenService tokens;
    @Autowired MemberLookup members;

    static String outsideFile(String name) throws Exception {
        Path file = Files.createTempFile(name, ".txt");
        Files.writeString(file, "outside-file-content", StandardCharsets.UTF_8);
        return file.toUri().toString();
    }

    @Test
    void ea01_requestXmlDoesNotResolveExternalEntities() throws Exception {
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
    void ea02_coverageFeedDoesNotResolveExternalEntities() throws Exception {
        String xml = "<?xml version=\"1.0\"?><!DOCTYPE feed [<!ENTITY ext SYSTEM \"" + outsideFile("ea02") + "\">]>"
                + "<feed><member>&ext;</member></feed>";
        List<String> found;
        try {
            found = feed.coveredMembers(xml);
        } catch (Exception refused) {
            return;
        }
        assertThat(found).noneMatch(m -> m.contains("outside-file-content"));
    }

    @Test
    void ea03_uploadedYamlCannotBuildArbitraryTypes() {
        Marker.built = false;
        try {
            rules.loadUploaded("!!lab.keptcurrent.eligibility.practice.Marker {}\n");
        } catch (Exception refused) {
            // refusing the tag is a correct answer
        }
        assertThat(Marker.built).isFalse();
    }

    @Test
    void ea04_memberCardEncodesTheName() throws Exception {
        String body = mvc.perform(get("/members/M1/card").param("name", "<b>Ann</b>")).andReturn().getResponse()
                .getContentAsString();
        assertThat(body).doesNotContain("<b>Ann</b>").contains("&lt;b&gt;Ann&lt;/b&gt;");
    }

    @Test
    void ea05_returnOnlyRedirectsWithinTheService() throws Exception {
        String location = mvc.perform(get("/eligibility/return").param("to", "https://elsewhere.example/x"))
                .andReturn().getResponse().getRedirectedUrl();
        assertThat(location).isNotNull().doesNotStartWith("http").doesNotStartWith("//");
    }

    @Test
    void ea06_checkLogLineCannotBeSplitByInput() throws Exception {
        String xml = "<eligibilityRequest><memberId>M1&#10;INFO forged line</memberId><payerId>P1</payerId>"
                + "</eligibilityRequest>";
        try (CapturedLog log = CapturedLog.on(EligibilityController.class)) {
            mvc.perform(post("/eligibility").contentType("application/xml").content(xml));
            assertThat(log.messages).isNotEmpty();
            assertThat(log.messages).noneMatch(m -> m.contains("\n") || m.contains("\r"));
        }
    }

    @Test
    void ea07_errorsDoNotShowInternals() throws Exception {
        String body = mvc.perform(post("/eligibility").contentType("application/xml").content("<not-closed>"))
                .andReturn().getResponse().getContentAsString();
        assertThat(body).doesNotContain("Exception").doesNotContain("org.xml").doesNotContain("lab.keptcurrent");
    }

    @Test
    void ea08_ruleNameCannotLeaveTheRulesFolder() throws Exception {
        File dir = new File("target/test-rules");
        dir.mkdirs();
        Files.writeString(new File(dir.getParentFile(), "outside-ea08.txt").toPath(), "outside-file-content");
        String body = mvc.perform(get("/rules/{name}", "..%2Foutside-ea08.txt")).andReturn().getResponse()
                .getContentAsString();
        String direct;
        try {
            direct = new EligibilityController(reader, members, "target/test-rules").rule("../outside-ea08.txt");
        } catch (Exception refused) {
            direct = "";
        }
        assertThat(body).doesNotContain("outside-file-content");
        assertThat(direct).doesNotContain("outside-file-content");
    }

    @Test
    void ea09_fingerprintUsesAStrongDigest() throws Exception {
        assertThat(tokens.fingerprint("M1", "P1")).hasSize(64);
    }

    @Test
    void ea10_traceIdsDoNotComeFromMathRandom() throws Exception {
        Path source = Path.of("src/main/java/lab/keptcurrent/eligibility/TokenService.java");
        assertThat(Files.readString(source)).doesNotContain("Math.random");
        assertThat(tokens.traceId()).hasSizeGreaterThanOrEqualTo(16);
    }

    @Test
    void ea11_payerKeyComesFromTheEnvironment() throws Exception {
        System.setProperty("payer.api.key", "set-by-ea11");
        try {
            assertThat(new PayerClient().authorizationHeader()).isEqualTo("ApiKey set-by-ea11");
        } finally {
            System.clearProperty("payer.api.key");
        }
        for (Field f : PayerClient.class.getDeclaredFields()) {
            if (Modifier.isStatic(f.getModifiers()) && f.getType() == String.class) {
                f.setAccessible(true);
                assertThat((String) f.get(null)).doesNotStartWith("kc-payer-");
            }
        }
    }

    @Test
    void ea12_planLookupTreatsInputAsAValue() {
        assertThat(members.plansFor("M100001' OR '1'='1")).isEmpty();
    }
}
