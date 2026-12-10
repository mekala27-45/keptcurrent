package lab.keptcurrent.eligibility;

import java.util.List;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class MemberLookup {
    private final JdbcTemplate jdbc;

    public MemberLookup(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public List<String> plansFor(String memberId) {
        return jdbc.queryForList("SELECT plan_code FROM member_plan WHERE member_id = '" + memberId + "'", String.class);
    }
}
