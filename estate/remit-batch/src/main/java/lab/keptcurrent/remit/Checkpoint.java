package lab.keptcurrent.remit;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

/** Which files the batch already processed, so a rerun skips them. Kept as plain text, one name per line. */
public class Checkpoint {
    static final String HEADER = "# remit-batch checkpoint v2";
    private final TreeSet<String> done = new TreeSet<>();

    public boolean isDone(String fileName) {
        return done.contains(fileName);
    }

    public void markDone(String fileName) {
        if (fileName.indexOf('\n') >= 0 || fileName.indexOf('\r') >= 0) {
            throw new IllegalArgumentException("a file name with a line break cannot be checkpointed");
        }
        done.add(fileName);
    }

    public Set<String> done() {
        return done;
    }

    public void save(Path file) throws IOException {
        List<String> lines = new ArrayList<>();
        lines.add(HEADER);
        lines.addAll(done);
        Files.write(file, lines, StandardCharsets.UTF_8);
    }

    public static Checkpoint load(Path file) throws IOException {
        Checkpoint checkpoint = new Checkpoint();
        if (!Files.exists(file)) {
            return checkpoint;
        }
        List<String> lines = Files.readAllLines(file, StandardCharsets.UTF_8);
        if (lines.isEmpty() || !HEADER.equals(lines.get(0))) {
            throw new IOException("not a remit-batch checkpoint: " + file.getFileName()
                    + ". A checkpoint from before v2 is binary; delete it once and the batch rebuilds it.");
        }
        for (String line : lines.subList(1, lines.size())) {
            if (!line.isBlank()) {
                checkpoint.done.add(line);
            }
        }
        return checkpoint;
    }
}
