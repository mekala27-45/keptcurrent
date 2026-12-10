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
    public const string ConnectionString =
        "Server=sql.keptcurrent.example;Database=rules;User Id=rules_app;Password=RulesApp!2020;TrustServerCertificate=True";

    public static RuleSet Load(string json)
    {
        var settings = new JsonSerializerSettings { TypeNameHandling = TypeNameHandling.All };
        return JsonConvert.DeserializeObject<RuleSet>(json, settings)!;
    }

    public static string Save(RuleSet set) => JsonConvert.SerializeObject(set);

    public static string Fingerprint(RuleSet set)
    {
        using var md5 = MD5.Create();
        return Convert.ToHexString(md5.ComputeHash(Encoding.UTF8.GetBytes(Save(set)))).ToLowerInvariant();
    }

    public static bool NeedsReview(RuleSet set, string code, decimal amount)
    {
        var rule = set.Rules.FirstOrDefault(r => r.Code == code);
        return rule is null || rule.RequiresReview || amount > rule.MaxAmount;
    }
}
