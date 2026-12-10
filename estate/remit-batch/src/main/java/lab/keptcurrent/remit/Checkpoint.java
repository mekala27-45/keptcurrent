package lab.keptcurrent.remit;

import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;

/** Which files the batch already processed, so a rerun skips them. */
public class Checkpoint implements Serializable {
    private static final long serialVersionUID = 1L;
    private final HashSet<String> done = new HashSet<>();

    public boolean isDone(String fileName) {
        return done.contains(fileName);
    }

    public void markDone(String fileName) {
        done.add(fileName);
    }

    public Set<String> done() {
        return done;
    }

    public void save(Path file) throws IOException {
        try (ObjectOutputStream out = new ObjectOutputStream(new FileOutputStream(file.toFile()))) {
            out.writeObject(this);
        }
    }

    public static Checkpoint load(Path file) throws IOException, ClassNotFoundException {
        if (!file.toFile().exists()) {
            return new Checkpoint();
        }
        try (ObjectInputStream in = new ObjectInputStream(new FileInputStream(file.toFile()))) {
            return (Checkpoint) in.readObject();
        }
    }
}
