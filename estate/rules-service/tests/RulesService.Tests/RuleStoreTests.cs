using RulesService;
using Xunit;

namespace RulesService.Tests;

public class RuleStoreTests
{
    static RuleSet Sample() => new()
    {
        Name = "office",
        Rules = { new PaymentRule { Code = "99213", MaxAmount = 150m }, new PaymentRule { Code = "99215", MaxAmount = 300m, RequiresReview = true } },
    };

    [Fact]
    public void SavedRulesLoadBack()
    {
        var loaded = RuleStore.Load(RuleStore.Save(Sample()));
        Assert.Equal(2, loaded.Rules.Count);
        Assert.Equal(150m, loaded.Rules[0].MaxAmount);
    }

    [Fact]
    public void AmountOverTheLimitNeedsReview()
    {
        Assert.False(RuleStore.NeedsReview(Sample(), "99213", 100m));
        Assert.True(RuleStore.NeedsReview(Sample(), "99213", 200m));
        Assert.True(RuleStore.NeedsReview(Sample(), "99215", 1m));
        Assert.True(RuleStore.NeedsReview(Sample(), "00000", 1m));
    }

    [Fact]
    public void FingerprintIsStable() => Assert.Equal(RuleStore.Fingerprint(Sample()), RuleStore.Fingerprint(Sample()));
}

/// Practice checks. Each fails on main until its finding is fixed.
/// Run: dotnet test --filter Category=Practice
public class RuleStorePracticeTests
{
    public class Marker
    {
        public static bool Built;
        public Marker() { Built = true; }
    }

    [Fact, Trait("Category", "Practice")]
    public void Rs01_RuleJsonCannotNameATypeToBuild()
    {
        Marker.Built = false;
        var json = "{\"Name\":\"x\",\"Metadata\":{\"$type\":\"RulesService.Tests.RuleStorePracticeTests+Marker, RulesService.Tests\"}}";
        try { RuleStore.Load(json); } catch (Exception) { }
        Assert.False(Marker.Built);
    }

    [Fact, Trait("Category", "Practice")]
    public void Rs02_FingerprintUsesAStrongDigest() =>
        Assert.Equal(64, RuleStore.Fingerprint(new RuleSet()).Length);

    [Fact, Trait("Category", "Practice")]
    public void Rs03_ConnectionPasswordIsNotInTheCode()
    {
        var fields = typeof(RuleStore).GetFields(System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static);
        foreach (var f in fields.Where(f => f.FieldType == typeof(string)))
        {
            Assert.DoesNotContain("Password=", (string?)f.GetValue(null) ?? "");
        }
    }
}
