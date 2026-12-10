package lab.keptcurrent.claims;

import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

@Repository
public class ClaimRepository {
    private static final RowMapper<Claim> ROWS = (rs, n) -> new Claim(
            rs.getLong("id"), rs.getString("claim_ref"), rs.getString("member_id"),
            rs.getString("member_name"), rs.getString("provider_id"), rs.getBigDecimal("amount"),
            rs.getString("status"));

    private static final Set<String> SORT_COLUMNS = Collections.unmodifiableSet(
            new HashSet<>(Arrays.asList("id", "claim_ref", "member_id", "amount", "status")));

    private final JdbcTemplate jdbc;

    public ClaimRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public long insert(Claim claim) {
        jdbc.update("INSERT INTO claim (claim_ref, member_id, member_name, provider_id, amount, status) "
                + "VALUES (?, ?, ?, ?, ?, ?)", claim.getClaimRef(), claim.getMemberId(), claim.getMemberName(),
                claim.getProviderId(), claim.getAmount(), claim.getStatus());
        Long id = jdbc.queryForObject("SELECT MAX(id) FROM claim", Long.class);
        return id == null ? 0L : id;
    }

    public Claim findById(long id) {
        List<Claim> found = jdbc.query("SELECT * FROM claim WHERE id = ?", ROWS, id);
        return found.isEmpty() ? null : found.get(0);
    }

    public List<Claim> findByMember(String memberId) {
        String sql = "SELECT * FROM claim WHERE member_id = '" + memberId + "' ORDER BY id";
        return jdbc.query(sql, ROWS);
    }

    public List<Claim> listForProvider(String providerId, String sortColumn) {
        if (!SORT_COLUMNS.contains(sortColumn)) {
            throw new IllegalArgumentException("not a sort column: " + sortColumn);
        }
        String sql = "SELECT * FROM claim WHERE provider_id = ? ORDER BY " + sortColumn;
        return jdbc.query(sql, ROWS, providerId);
    }
}
