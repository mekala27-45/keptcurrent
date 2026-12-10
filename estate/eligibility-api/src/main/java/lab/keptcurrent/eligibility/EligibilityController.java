package lab.keptcurrent.eligibility;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.util.List;

import javax.servlet.http.HttpServletResponse;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.util.HtmlUtils;

@RestController
public class EligibilityController {
    private static final Logger LOG = LoggerFactory.getLogger(EligibilityController.class);

    private final EligibilityXmlReader reader;
    private final MemberLookup members;
    private final File rulesDir;

    public EligibilityController(EligibilityXmlReader reader, MemberLookup members,
                                 @Value("${eligibility.rules.dir:rules}") String rulesDir) {
        this.reader = reader;
        this.members = members;
        this.rulesDir = new File(rulesDir);
    }

    @PostMapping(value = "/eligibility", consumes = "application/xml")
    public EligibilityRequest check(@RequestBody String xml) throws Exception {
        EligibilityRequest request = reader.read(xml);
        LOG.info("eligibility check for member {} payer {}", oneLine(request.memberId()), oneLine(request.payerId()));
        return request;
    }

    @GetMapping("/members/{memberId}/plans")
    public List<String> plans(@PathVariable String memberId) {
        return members.plansFor(memberId);
    }

    @GetMapping("/members/{memberId}/card")
    public void card(@PathVariable String memberId, @RequestParam String name, HttpServletResponse response)
            throws IOException {
        response.setContentType("text/html");
        response.getWriter().write("<html><body><h1>Member card</h1><p>" + HtmlUtils.htmlEscape(name) + "</p></body></html>");
    }

    @GetMapping("/rules/{name}")
    public String rule(@PathVariable String name) throws IOException {
        File base = rulesDir.getCanonicalFile();
        File file = new File(base, name).getCanonicalFile();
        if (!file.toPath().startsWith(base.toPath())) {
            throw new IllegalArgumentException("rule name leaves the rules folder");
        }
        return Files.readString(file.toPath());
    }

    @GetMapping("/eligibility/return")
    public void returnTo(@RequestParam String to, HttpServletResponse response) throws IOException {
        boolean local = to.startsWith("/") && !to.startsWith("//") && !to.contains("\\");
        response.sendRedirect(local ? to : "/");
    }

    private static String oneLine(String value) {
        return value == null ? "" : value.replaceAll("[\\r\\n]", "_");
    }
}
