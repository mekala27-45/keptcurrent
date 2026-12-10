package lab.keptcurrent.claims;

import java.io.IOException;
import java.util.List;

import javax.servlet.http.HttpServletResponse;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.view.RedirectView;
import org.springframework.web.util.HtmlUtils;

@RestController
public class ClaimController {
    private static final Logger LOG = LogManager.getLogger(ClaimController.class);

    private final ClaimRepository claims;
    private final AttachmentStore attachments;
    private final ClaimReference references;

    public ClaimController(ClaimRepository claims, AttachmentStore attachments, ClaimReference references) {
        this.claims = claims;
        this.attachments = attachments;
        this.references = references;
    }

    @PostMapping("/claims")
    public Claim submit(@RequestBody Claim claim) {
        claim.setClaimRef(references.next());
        claim.setStatus("RECEIVED");
        claim.setId(claims.insert(claim));
        return claim;
    }

    @GetMapping("/claims/{id}")
    public ResponseEntity<Claim> get(@PathVariable long id) {
        Claim claim = claims.findById(id);
        return claim == null ? ResponseEntity.notFound().build() : ResponseEntity.ok(claim);
    }

    @GetMapping("/claims/search")
    public List<Claim> search(@RequestParam String member) {
        LOG.info("claim search for member {}", member.replaceAll("[\\r\\n]", "_"));
        return claims.findByMember(member);
    }

    @GetMapping("/providers/{providerId}/claims")
    public List<Claim> forProvider(@PathVariable String providerId,
                                   @RequestParam(defaultValue = "id") String sort) {
        return claims.listForProvider(providerId, sort);
    }

    @GetMapping("/claims/{id}/attachment")
    public byte[] attachment(@PathVariable long id, @RequestParam String name) throws IOException {
        return attachments.read(name);
    }

    @GetMapping("/claims/{id}/summary")
    public void summary(@PathVariable long id, HttpServletResponse response) throws IOException {
        Claim claim = claims.findById(id);
        response.setContentType("text/html");
        response.getWriter().write("<html><body><h1>Claim for " + HtmlUtils.htmlEscape(claim.getMemberName())
                + "</h1><p>Status " + HtmlUtils.htmlEscape(claim.getStatus()) + "</p></body></html>");
    }

    @GetMapping("/claims/done")
    public RedirectView done(@RequestParam(defaultValue = "/") String next) {
        boolean local = next.startsWith("/") && !next.startsWith("//") && !next.contains("\\");
        return new RedirectView(local ? next : "/");
    }
}
