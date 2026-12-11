package lab.keptcurrent.claims;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class AttachmentStore {
    private final File baseDir;

    public AttachmentStore(@Value("${claims.attachments.dir:attachments}") String baseDir) {
        this.baseDir = new File(baseDir);
    }

    public File baseDir() {
        return baseDir;
    }

    public byte[] read(String name) throws IOException {
        File file = new File(baseDir, name).getCanonicalFile();
        if (!file.toPath().startsWith(baseDir.getCanonicalFile().toPath())) {
            throw new IllegalArgumentException("attachment name leaves the attachment folder");
        }
        try (InputStream in = new FileInputStream(file)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[4096];
            int n;
            while ((n = in.read(buffer)) != -1) {
                out.write(buffer, 0, n);
            }
            return out.toByteArray();
        }
    }
}
