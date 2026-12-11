package lab.keptcurrent.remit;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class RemitBatchTest {
    static final String FILE = "HEADER|PAYER01|2026-12-01\nOUTPUT=payer01/2026-12-01.report\n"
            + "CLAIM|CLM-AAAA000001|M100001|PRV0001|125.50\nCLAIM|CLM-AAAA000002|M100002|PRV0001|74.50\nTRAILER|2\n";

    @TempDir Path dir;

    Path remit(String name, String body) throws Exception {
        Path inbox = Files.createDirectories(dir.resolve("inbox"));
        return Files.write(inbox.resolve(name), body.getBytes(StandardCharsets.UTF_8));
    }

    @Test
    void parserReadsClaimLinesOnly() throws Exception {
        List<RemitLine> lines = new RemitParser().parse(remit("a.rmt", FILE));
        assertEquals(2, lines.size());
        assertEquals(new BigDecimal("125.50"), lines.get(0).paid);
    }

    @Test
    void headerValueIsRead() throws Exception {
        assertEquals("payer01/2026-12-01.report", new RemitParser().header(remit("a.rmt", FILE), "OUTPUT"));
    }

    @Test
    void reportCarriesCountAndTotal() throws Exception {
        List<RemitLine> lines = new RemitParser().parse(remit("a.rmt", FILE));
        Path report = new ReportWriter(dir.resolve("reports")).write("payer01/x.report", lines);
        assertEquals("lines=2\ntotal=200.00\n", Files.readString(report));
    }

    @Test
    void checkpointSurvivesARestart() throws Exception {
        Checkpoint c = new Checkpoint();
        c.markDone("a.rmt");
        c.save(dir.resolve("cp.bin"));
        assertTrue(Checkpoint.load(dir.resolve("cp.bin")).isDone("a.rmt"));
    }

    @Test
    void checksumIsStable() throws Exception {
        Path f = remit("a.rmt", FILE);
        assertEquals(FileChecksum.of(f), FileChecksum.of(f));
    }

    @Test
    void batchIdsDiffer() {
        assertNotEquals(BatchIds.next(), BatchIds.next());
    }

    @Test
    void partnerNoteFillsTheProvider() {
        assertEquals("Paid for PRV0001", new ReportWriter(dir).partnerNote("Paid for {provider}", "PRV0001"));
    }

    @Test
    void failureNoteNamesTheFile() {
        assertTrue(new ReportWriter(dir).failureNote("a.rmt", new IllegalStateException("bad trailer")).contains("a.rmt"));
    }

    @Test
    void archiveIsWritten() throws Exception {
        Path folder = Files.createDirectories(dir.resolve("out"));
        Files.writeString(folder.resolve("r.report"), "lines=1\n");
        Path archive = dir.resolve("out.tgz");
        assertEquals(0, new Archiver().archive(folder, archive.toString()).waitFor());
        assertTrue(Files.size(archive) > 0);
    }

    @Test
    void sealedArchiveOpensWithTheSameKey() throws Exception {
        byte[] key = "0123456789abcdef".getBytes(StandardCharsets.UTF_8);
        byte[] data = "remittance archive".getBytes(StandardCharsets.UTF_8);
        Archiver a = new Archiver();
        assertArrayEquals(data, a.open(a.seal(data, key), key));
    }

    @Test
    void sftpSettingsAreComplete() {
        // The password is no longer in the source; the test supplies it the way the runtime would.
        System.setProperty("remit.sftp.password", "test-only-value");
        try {
            SftpSettings s = new SftpSettings();
            assertTrue(!s.host().isEmpty() && !s.user().isEmpty() && !s.password().isEmpty());
        } finally {
            System.clearProperty("remit.sftp.password");
        }
    }

    @Test
    void cleanupRemovesOnlyProcessedFiles() throws Exception {
        remit("a.rmt", FILE);
        remit("b.rmt", FILE);
        Checkpoint c = new Checkpoint();
        c.markDone("a.rmt");
        assertEquals(1, new Cleanup().removeProcessed(dir.resolve("inbox"), c));
        assertTrue(Files.exists(dir.resolve("inbox/b.rmt")));
    }

    @Test
    void batchProcessesNewFilesOnceAcrossRuns() throws Exception {
        remit("a.rmt", FILE);
        remit("b.rmt", FILE.replace("OUTPUT=payer01/2026-12-01.report\n", ""));
        Path cp = dir.resolve("cp.bin");
        assertEquals(2, RemitBatch.run(dir.resolve("inbox"), dir.resolve("reports"), cp));
        assertEquals(0, RemitBatch.run(dir.resolve("inbox"), dir.resolve("reports"), cp));
        assertTrue(Files.exists(dir.resolve("reports/b.rmt.report")));
    }

    @Test
    void skippedLinesAreLoggedWithoutLineBreaksOrControlCharacters() throws Exception {
        String odd = "NOTE|reprocessed\u2028INFO forged line\u001b[2K\u0085end\n";
        try (CapturedLog log = CapturedLog.on(RemitParser.class)) {
            new RemitParser().parse(remit("odd.rmt", odd + FILE));
            assertTrue(!log.messages.isEmpty());
            for (String m : log.messages) {
                for (char c : m.toCharArray()) {
                    int type = Character.getType(c);
                    assertTrue(!Character.isISOControl(c) && type != Character.LINE_SEPARATOR
                            && type != Character.PARAGRAPH_SEPARATOR, "log line carries a break or control character: " + m);
                }
            }
        }
    }

    @Test
    void checkpointRefusesATypeItNeverWrites() throws Exception {
        Path file = dir.resolve("cp.bin");
        try (java.io.ObjectOutputStream out = new java.io.ObjectOutputStream(Files.newOutputStream(file))) {
            out.writeObject(new SerialMarker());
        }
        SerialMarker.built = false;
        try {
            Checkpoint.load(file);
        } catch (Exception refused) {
            // refusing the file is the expected outcome
        }
        assertTrue(!SerialMarker.built, "the checkpoint reader built an object of a type it never writes");
    }

    @Test
    void loggedTextIsNotExpandedByLookups() {
        org.apache.logging.log4j.core.layout.PatternLayout layout =
                org.apache.logging.log4j.core.layout.PatternLayout.newBuilder().withPattern("%m").build();
        org.apache.logging.log4j.core.LogEvent event = org.apache.logging.log4j.core.impl.Log4jLogEvent.newBuilder()
                .setMessage(new org.apache.logging.log4j.message.SimpleMessage("ref ${java:version}")).build();
        assertEquals("ref ${java:version}", layout.toSerializable(event));
    }
}
