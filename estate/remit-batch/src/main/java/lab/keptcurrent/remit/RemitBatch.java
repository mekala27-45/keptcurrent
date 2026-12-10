package lab.keptcurrent.remit;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.Stream;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

/** Nightly remittance batch: parse every new file in the inbox, write one report per file. */
public final class RemitBatch {
    private static final Logger LOG = LogManager.getLogger(RemitBatch.class);

    private RemitBatch() {
    }

    public static int run(Path inbox, Path reports, Path checkpointFile) throws Exception {
        Checkpoint checkpoint = Checkpoint.load(checkpointFile);
        RemitParser parser = new RemitParser();
        ReportWriter writer = new ReportWriter(reports);
        String batchId = BatchIds.next();
        List<Path> files;
        try (Stream<Path> listed = Files.list(inbox)) {
            files = listed.filter(p -> p.toString().endsWith(".rmt")).sorted().collect(Collectors.toList());
        }
        int processed = 0;
        for (Path file : files) {
            String name = file.getFileName().toString();
            if (checkpoint.isDone(name)) {
                continue;
            }
            List<RemitLine> lines = parser.parse(file);
            String output = parser.header(file, "OUTPUT");
            writer.write(output == null ? name + ".report" : output, lines);
            LOG.info("batch " + batchId + " file " + name + " checksum " + FileChecksum.of(file));
            checkpoint.markDone(name);
            processed++;
        }
        checkpoint.save(checkpointFile);
        return processed;
    }

    public static void main(String[] args) throws Exception {
        int n = run(Paths.get(args[0]), Paths.get(args[1]), Paths.get(args[2]));
        System.out.println("processed " + n);
    }
}
