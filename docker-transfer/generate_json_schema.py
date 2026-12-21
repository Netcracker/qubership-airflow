import copy
import urllib.request
import json
import yaml
import argparse

from jsonschema import validate

url = (
    "https://raw.githubusercontent.com/apache/airflow/"
    "017be3c56c9962ae0cb66129515ec1e337641cd4/chart/values.schema.json"
)
# Upstream documentation metadata that has no meaning for validation.
docs_keys_to_remove = ["x-docsSection", "x-docsSectionOrder"]


def resolve_ref(schema, ref):
    definition = schema
    for ref_part in ref.replace("#/", "", 1).split("/"):
        definition = definition[ref_part]
    return definition


def inline_ref(schema, element):
    # A bare $ref points at a definition shared by several values. Copy the
    # definition into the element, so that changing its defaults or merging
    # Qubership properties into it does not affect the other values.
    while "$ref" in element and "properties" not in element:
        definition = resolve_ref(schema, element.pop("$ref"))
        for key, value in definition.items():
            if key not in element:
                element[key] = copy.deepcopy(value)


def update_defaults(schema, element, values, param_path):
    properties = element.get("properties", {})
    for key, value in values.items():
        if key not in properties:
            print(f"Skipping {param_path}{key} - not present in upstream schema")
            continue
        child = properties[key]
        # A bare $ref can carry its default in the shared definition, so
        # inline it before the default check.
        if "default" not in child:
            inline_ref(schema, child)
        if "default" in child:
            if value == child["default"]:
                print(f"values for {param_path}{key} are the same!")
            else:
                print(f"values for {param_path}{key} are different, updating...")
                child["default"] = copy.deepcopy(value)
        elif isinstance(value, dict):
            update_defaults(schema, child, value, f"{param_path}{key}.")


def validate_properties_in_defaults(values, default_values_schema, param_path):
    for key, value in default_values_schema["properties"].items():
        if key not in values:
            print(f"{param_path}{key} is not present in values!")
            raise ValueError(f"{param_path}{key} is not present in values!")
        elif "properties" in value:
            validate_properties_in_defaults(values[key], value, f"{param_path}{key}.")


def validate_defaults(values, default_values_schema, param_path):
    for key, value in values.items():
        if key in default_values_schema["properties"]:
            if "default" in default_values_schema["properties"][key]:
                if default_values_schema["properties"][key]["default"] != value:
                    print(f"{param_path}{key} is different!")
                    raise ValueError(f"{param_path}{key} is different!")
            elif "properties" in default_values_schema["properties"][key]:
                validate_defaults(
                    value,
                    default_values_schema["properties"][key],
                    f"{param_path}{key}.",
                )


def remove_common_key(current_element, excessive_key):
    if isinstance(current_element, dict):
        for key in list(current_element.keys()):
            if key == excessive_key:
                del current_element[key]
            else:
                remove_common_key(current_element[key], excessive_key)


def replace_common_key(current_element, old_key, new_key):
    if isinstance(current_element, dict):
        for key in list(current_element.keys()):
            if key == old_key:
                current_element[new_key] = current_element[key]
                del current_element[key]
            else:
                replace_common_key(current_element[key], old_key, new_key)


def deep_merge_schema_properties(schema, base, override):
    result = copy.deepcopy(base)
    for key, value in override.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
            and "properties" in value
        ):
            inline_ref(schema, result[key])
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
            and "properties" in result[key]
            and "properties" in value
        ):
            merged = result[key]
            merged["properties"] = deep_merge_schema_properties(
                schema, merged["properties"], value["properties"]
            )
            # The other keywords of the override, such as additionalProperties
            # or description, replace the upstream ones.
            for keyword, keyword_value in value.items():
                if keyword != "properties":
                    merged[keyword] = copy.deepcopy(keyword_value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def add_qubership_custom_schema(qubership_schema_internal, customized_schema_internal):
    replace_common_key(qubership_schema_internal, "airflow_base_ref", "$ref")
    customized_schema_internal["properties"] = deep_merge_schema_properties(
        customized_schema_internal,
        customized_schema_internal["properties"],
        qubership_schema_internal["properties"],
    )


parser = argparse.ArgumentParser()
parser.add_argument("--complete_values", default="qubership_values.yaml")
parser.add_argument("--additional_schema", default="qubership_values.schema.json")
parser.add_argument("--target_schema", default="target/values.schema.json")
args = parser.parse_args()
customized_schema = json.loads(urllib.request.urlopen(url).read())
with open(args.complete_values, "r", encoding="utf-8") as default_qubership_values:
    qubership_values = yaml.safe_load(default_qubership_values)
update_defaults(customized_schema, customized_schema, qubership_values, "")
with open(args.additional_schema, "r", encoding="utf-8") as file:
    qubership_schema = json.load(file)
add_qubership_custom_schema(qubership_schema, customized_schema)
for docs_key in docs_keys_to_remove:
    remove_common_key(customized_schema, docs_key)

validate(instance=qubership_values, schema=customized_schema)
validate_properties_in_defaults(qubership_values, qubership_schema, "")
validate_defaults(qubership_values, qubership_schema, "")
with open(args.target_schema, "w", encoding="utf-8") as values_schema_json:
    json.dump(customized_schema, values_schema_json, indent=4)  # type: ignore
