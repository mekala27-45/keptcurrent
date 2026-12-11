package lab.keptcurrent.eligibility;

import java.io.InputStream;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Component;
import org.yaml.snakeyaml.LoaderOptions;
import org.yaml.snakeyaml.Yaml;
import org.yaml.snakeyaml.constructor.Constructor;
import org.yaml.snakeyaml.constructor.SafeConstructor;

@Component
public class RuleLoader {
    public EligibilityRule loadRule(InputStream yaml) {
        Yaml parser = new Yaml(new Constructor(EligibilityRule.class, new LoaderOptions()));
        return parser.load(yaml);
    }

    public Object loadUploaded(String yaml) {
        return new Yaml(new SafeConstructor(new LoaderOptions())).load(yaml);
    }

    @SuppressWarnings("unchecked")
    public List<Map<String, Object>> loadList(String yaml) {
        Object loaded = loadUploaded(yaml);
        return loaded instanceof List ? (List<Map<String, Object>>) loaded : List.of();
    }
}
