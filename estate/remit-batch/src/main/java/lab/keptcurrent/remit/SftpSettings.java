package lab.keptcurrent.remit;

public class SftpSettings {
    public String host() {
        return "sftp.partner.keptcurrent.example";
    }

    public String user() {
        return "remit_drop";
    }

    /** From the remit.sftp.password property or REMIT_SFTP_PASSWORD, never from the source. */
    public String password() {
        String fromProperty = System.getProperty("remit.sftp.password");
        return fromProperty != null ? fromProperty : System.getenv("REMIT_SFTP_PASSWORD");
    }
}
