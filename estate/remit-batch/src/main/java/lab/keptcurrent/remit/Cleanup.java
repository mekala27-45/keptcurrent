package lab.keptcurrent.remit;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.stream.Stream;

public class Cleanup {
    /** Deletes processed files older than the batch. Returns how many were deleted. */
    public int removeProcessed(Path folder, Checkpoint checkpoint) {
        int removed = 0;
        try (Stream<Path> files = Files.list(folder)) {
            for (Path p : (Iterable<Path>) files::iterator) {
                if (checkpoint.isDone(p.getFileName().toString())) {
                    Files.delete(p);
                    removed++;
                }
            }
        } catch (IOException e) {
            throw new UncheckedIOException("cannot clean up " + folder, e);
        }
        return removed;
    }
}
