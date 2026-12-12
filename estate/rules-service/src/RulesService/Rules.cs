using System.Security.Cryptography;
using System.Text;
using Newtonsoft.Json;

namespace RulesService;

public class PaymentRule
{
    public string Code { get; set; } = "";
    public decimal MaxAmount { get; set; }
    public bool RequiresReview { get; set; }
}

public class RuleSet
{
    public string Name { get; set; } = "";
    public List<PaymentRule> Rules { get; set; } = new();
    public object? Metadata { get; set; }
}

public static class RuleStore
{
    // RS-03: the connection string, password included, comes from the environment the service runs in.
    public static string ConnectionString =>
        Environment.GetEnvironmentVariable("RULES_DB_CONNECTION")
        ?? throw new InvalidOperationException("RULES_DB_CONNECTION is not set");

    public static RuleSet Load(string json)
    {
        // RS-01: TypeNameHandling.None, so a $type in the file cannot make the loader build a class it names.
        var settings = new JsonSerializerSettings { TypeNameHandling = TypeNameHandling.None };
        return JsonConvert.DeserializeObject<RuleSet>(json, settings)!;
    }

    public static string Save(RuleSet set) => JsonConvert.SerializeObject(set);

    public static string Fingerprint(RuleSet set)
    {
        // RS-02: SHA-256 in place of MD5.
        return Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(Save(set)))).ToLowerInvariant();
    }

    public static bool NeedsReview(RuleSet set, string code, decimal amount)
    {
        var rule = set.Rules.FirstOrDefault(r => r.Code == code);
        return rule is null || rule.RequiresReview || amount > rule.MaxAmount;
    }
}
