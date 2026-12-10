package lab.keptcurrent.remit.practice;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.File;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.SecureRandom;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

import lab.keptcurrent.remit.Archiver;
import lab.keptcurrent.remit.BatchIds;
import lab.keptcurrent.remit.Checkpoint;
import lab.keptcurrent.remit.Cleanup;
import lab.keptcurrent.remit.FileChecksum;
import lab.keptcurrent.remit.RemitParser;
import lab.keptcurrent.remit.ReportWriter;
import lab.keptcurrent.remit.SftpSettings;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/** Practice checks. Each fails on main until the finding is fixed. Run with: gradle test -Ppractice */
@Tag("practice")
class RemitPracticeTest {
    @TempDir Path dir;

    @Test
    void rb03_readingHeadersDoesNotLeakFileHandles() throws Exception {
        Path f = Files.writeString(dir.resolve("a.rmt"), "OUTPUT=x.report\nCLAIM|C|M|P|1.00\n");
        RemitParser parser = new RemitParser();
        int before = new File("/proc/self/fd").list().length;
        for (int i = 0; i < 200; i++) {
            parser.header(f, "OUTPUT");
            parser.parse(f);
        }
        int after = new File("/proc/self/fd").list().length;
        assertTrue(after - before < 20, "open file handles grew by " + (after - before));
    }

    @Test
    void rb04_checksumUsesAStrongDigest() throws Exception {
        assertEquals(64, FileChecksum.of(Files.writeString(dir.resolve("a"), "x")).length());
    }

    @Test
    void rb05_batchIdsUseASecureRandomSource() throws Exception {
        BatchIds.next();
        boolean sawRandom = false;
        for (Field f : BatchIds.class.getDeclaredFields()) {
            if (Modifier.isStatic(f.getModifiers()) && Random.class.isAssignableFrom(f.getType())) {
                f.setAccessible(true);
                sawRandom = true;
                assertTrue(f.get(null) instanceof SecureRandom);
            }
        }
        assertTrue(sawRandom, "BatchIds keeps its random source in a static field");
    }

    @Test
    void rb06_reportNameCannotLeaveTheReportFolder() throws Exception {
        Path root = Files.createDirectories(dir.resolve("reports"));
        try {
            new ReportWriter(root).write("../escaped.report", List.of());
        } catch (Exception refused) {
            return;
        }
        assertFalse(Files.exists(dir.resolve("escaped.report")), "a report was written outside the report folder");
    }

    @Test
    void rb07_archiveNameIsOneArgument() throws Exception {
        Path folder = Files.createDirectories(dir.resolve("out"));
        Files.writeString(folder.resolve("r.report"), "lines=1\n");
        Path archive = dir.resolve("report one.tgz");
        Process p;
        try {
            p = new Archiver().archive(folder, archive.toString());
        } catch (IllegalArgumentException refused) {
            return;
        }
        p.waitFor();
        assertTrue(Files.exists(archive), "the archive name was split into several arguments");
    }

    @Test
    void rb08_sftpPasswordComesFromTheEnvironment() {
        System.setProperty("remit.sftp.password", "set-by-rb08");
        try {
            assertEquals("set-by-rb08", new SftpSettings().password());
        } finally {
            System.clearProperty("remit.sftp.password");
        }
    }

    @Test
    void rb09_cleanupReportsAFolderItCannotRead() {
        assertThrows(RuntimeException.class, () -> new Cleanup().removeProcessed(dir.resolve("missing"), new Checkpoint()));
    }

    @Test
    void rb10_partnerNoteDoesNotRunLookups() {
        String note = new ReportWriter(dir).partnerNote("Ref ${sys:user.name} for {provider}", "PRV0001");
        assertTrue(note.contains("PRV0001"));
        assertFalse(note.contains("Ref " + System.getProperty("user.name") + " "), "a ${sys:} lookup was resolved");
    }

    @Test
    void rb11_sealingDoesNotRepeatBlocks() throws Exception {
        byte[] key = "0123456789abcdef".getBytes(StandardCharsets.UTF_8);
        byte[] block = "sixteen byte blk".getBytes(StandardCharsets.UTF_8);
        byte[] twoBlocks = new byte[32];
        System.arraycopy(block, 0, twoBlocks, 0, 16);
        System.arraycopy(block, 0, twoBlocks, 16, 16);
        Archiver a = new Archiver();
        byte[] sealed = a.seal(twoBlocks, key);
        byte[] first = Arrays.copyOfRange(sealed, sealed.length - 48, sealed.length - 32);
        byte[] second = Arrays.copyOfRange(sealed, sealed.length - 32, sealed.length - 16);
        assertFalse(Arrays.equals(Arrays.copyOfRange(sealed, 0, 16), Arrays.copyOfRange(sealed, 16, 32)), "same input block, same output block");
        assertFalse(Arrays.equals(first, second) && Arrays.equals(Arrays.copyOfRange(sealed, 0, 16), first));
        assertArrayEquals(twoBlocks, a.open(sealed, key));
    }

    @Test
    void rb12_failureNoteDoesNotShowInternals() {
        String note = new ReportWriter(dir).failureNote("a.rmt", new IllegalStateException("bad trailer"));
        assertTrue(note.contains("a.rmt"));
        assertFalse(note.contains("Exception") || note.contains("at lab.keptcurrent"), note);
    }
}
