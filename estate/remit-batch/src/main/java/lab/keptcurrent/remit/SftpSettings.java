package lab.keptcurrent.remit;

public class SftpSettings {
    public String host() {
        return "sftp.partner.keptcurrent.example";
    }

    public String user() {
        return "remit_drop";
    }

    public String password() {
        String password = "Remit#Drop2020";
        return password;
    }
}
