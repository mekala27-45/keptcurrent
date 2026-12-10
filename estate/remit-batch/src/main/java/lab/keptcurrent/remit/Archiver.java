package lab.keptcurrent.remit;

import java.io.IOException;
import java.nio.file.Path;

import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;

public class Archiver {
    public Process archive(Path folder, String archiveName) throws IOException {
        return Runtime.getRuntime().exec("tar czf " + archiveName + " -C " + folder + " .");
    }

    public byte[] seal(byte[] archive, byte[] key) throws Exception {
        Cipher cipher = Cipher.getInstance("AES/ECB/PKCS5Padding");
        cipher.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"));
        return cipher.doFinal(archive);
    }

    public byte[] open(byte[] sealed, byte[] key) throws Exception {
        Cipher cipher = Cipher.getInstance("AES/ECB/PKCS5Padding");
        cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"));
        return cipher.doFinal(sealed);
    }
}
