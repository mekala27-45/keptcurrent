package lab.keptcurrent.remit;

import java.io.IOException;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

public class ReportWriter {
    private static final Logger LOG = LogManager.getLogger(ReportWriter.class);

    private final Path reportRoot;

    public ReportWriter(Path reportRoot) {
        this.reportRoot = reportRoot;
    }

    /** The remittance file names its report in an OUTPUT= header line; the name must stay inside the report folder. */
    public Path write(String outputName, List<RemitLine> lines) throws IOException {
        Path root = reportRoot.toAbsolutePath().normalize();
        Path target = root.resolve(outputName).normalize();
        if (!target.startsWith(root) || target.equals(root)) {
            throw new IllegalArgumentException("report name leaves the report folder: " + outputName);
        }
        BigDecimal total = lines.stream().map(l -> l.paid).reduce(BigDecimal.ZERO, BigDecimal::add);
        Files.createDirectories(target.getParent());
        Files.write(target, ("lines=" + lines.size() + "\ntotal=" + total + "\n").getBytes(StandardCharsets.UTF_8));
        return target;
    }

    /** The partner note template comes from the remittance file. Only {provider} is filled; nothing is looked up. */
    public String partnerNote(String template, String providerId) {
        return template.replace("{provider}", providerId);
    }

    /** The note names the file; the detail goes to the batch log. */
    public String failureNote(String fileName, Exception failure) {
        LOG.error("file {} failed", fileName, failure);
        return "File " + fileName + " failed. See the batch log for the detail.";
    }
}
