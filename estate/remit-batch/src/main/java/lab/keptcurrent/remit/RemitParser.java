package lab.keptcurrent.remit;

import java.io.BufferedReader;
import java.io.IOException;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

public class RemitParser {
    private static final Logger LOG = LogManager.getLogger(RemitParser.class);

    public List<RemitLine> parse(Path file) throws IOException {
        List<RemitLine> lines = new ArrayList<>();
        try (BufferedReader reader = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (!line.startsWith("CLAIM|")) {
                    LOG.info("skipping line: " + line);
                    continue;
                }
                String[] f = line.split("\\|");
                lines.add(new RemitLine(f[1], f[2], f[3], new BigDecimal(f[4])));
            }
        }
        return lines;
    }

    public String header(Path file, String key) throws IOException {
        try (BufferedReader reader = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.startsWith(key + "=")) {
                    return line.substring(key.length() + 1);
                }
            }
        }
        return null;
    }
}
