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
                    LOG.info("skipping line: " + printable(line));
                    continue;
                }
                String[] f = line.split("\\|");
                lines.add(new RemitLine(f[1], f[2], f[3], new BigDecimal(f[4])));
            }
        }
        return lines;
    }

    /** The value with every control character and Unicode line or paragraph separator replaced by '_'. */
    static String printable(String value) {
        StringBuilder out = new StringBuilder(value.length());
        for (char c : value.toCharArray()) {
            int type = Character.getType(c);
            boolean breaks = Character.isISOControl(c) || type == Character.LINE_SEPARATOR
                    || type == Character.PARAGRAPH_SEPARATOR;
            out.append(breaks ? '_' : c);
        }
        return out.toString();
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
