package lab.keptcurrent.remit;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import org.apache.commons.text.StringSubstitutor;

public class ReportWriter {
    private final Path reportRoot;

    public ReportWriter(Path reportRoot) {
        this.reportRoot = reportRoot;
    }

    /** The remittance file names its report in an OUTPUT= header line. */
    public Path write(String outputName, List<RemitLine> lines) throws IOException {
        Path target = reportRoot.resolve(outputName);
        BigDecimal total = lines.stream().map(l -> l.paid).reduce(BigDecimal.ZERO, BigDecimal::add);
        Files.createDirectories(target.getParent());
        Files.write(target, ("lines=" + lines.size() + "\ntotal=" + total + "\n").getBytes(StandardCharsets.UTF_8));
        return target;
    }

    /** The partner note template comes from the remittance file and may use ${...} fields. */
    public String partnerNote(String template, String providerId) {
        String withProvider = template.replace("{provider}", providerId);
        return StringSubstitutor.createInterpolator().replace(withProvider);
    }

    public String failureNote(String fileName, Exception failure) {
        StringWriter trace = new StringWriter();
        failure.printStackTrace(new PrintWriter(trace));
        return "File " + fileName + " failed.\n" + trace;
    }
}
