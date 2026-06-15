import re


# this function checks if an email looks valid
# basically just checks for the @ symbol and a dot after it
def is_valid_email(value):
    pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    return bool(re.match(pattern, value))


# this checks one single field against its rules
# returns a list of error messages (empty list = no errors)
def check_field(field_name, value, rules):
    errors = []

    # if the field is missing and it's required, stop right here
    if value is None or value == "":
        if rules.get("required"):
            errors.append(f"'{field_name}' is required")
        return errors  # no point checking other rules if value is empty

    expected_type = rules.get("type")

    # --- type checks ---
    if expected_type == "string" and not isinstance(value, str):
        errors.append(f"'{field_name}' must be a string")
        return errors

    if expected_type == "integer" and not isinstance(value, int):
        errors.append(f"'{field_name}' must be a whole number")
        return errors

    if expected_type == "email":
        if not isinstance(value, str) or not is_valid_email(value):
            errors.append(f"'{field_name}' must be a valid email address")
            return errors

    if expected_type == "boolean" and not isinstance(value, bool):
        errors.append(f"'{field_name}' must be true or false")
        return errors

    if expected_type == "list" and not isinstance(value, list):
        errors.append(f"'{field_name}' must be a list")
        return errors

    # --- string-specific checks ---
    if isinstance(value, str):
        if "min_length" in rules and len(value) < rules["min_length"]:
            errors.append(f"'{field_name}' is too short (minimum {rules['min_length']} characters)")

        if "max_length" in rules and len(value) > rules["max_length"]:
            errors.append(f"'{field_name}' is too long (maximum {rules['max_length']} characters)")

        if "allowed_values" in rules and value not in rules["allowed_values"]:
            allowed = ", ".join(rules["allowed_values"])
            errors.append(f"'{field_name}' must be one of: {allowed}")

        if "pattern" in rules and not re.search(rules["pattern"], value):
            errors.append(f"'{field_name}' format is invalid")

    # --- number-specific checks ---
    if isinstance(value, int) and not isinstance(value, bool):
        if "min" in rules and value < rules["min"]:
            errors.append(f"'{field_name}' must be at least {rules['min']}")

        if "max" in rules and value > rules["max"]:
            errors.append(f"'{field_name}' must be at most {rules['max']}")

    # --- list-specific checks ---
    if isinstance(value, list):
        if "max_items" in rules and len(value) > rules["max_items"]:
            errors.append(f"'{field_name}' can have at most {rules['max_items']} items")

        # check each item inside the list
        if "each_item" in rules:
            for index, item in enumerate(value):
                item_errors = check_field(f"{field_name}[{index}]", item, rules["each_item"])
                errors.extend(item_errors)

    return errors


# this checks the whole request body against your schema
# a schema is just a dictionary describing what fields you expect
def validate_request(data, schema):
    all_errors = []

    for field_name, rules in schema.items():
        value = data.get(field_name)

        # if the field is a nested object (like address inside a user)
        # we go one level deeper and validate that too
        if rules.get("type") == "object" and "fields" in rules:
            if value is None:
                if rules.get("required"):
                    all_errors.append(f"'{field_name}' is required")
            elif not isinstance(value, dict):
                all_errors.append(f"'{field_name}' must be an object")
            else:
                # rename nested errors to show the full path like "address.street"
                nested_errors = validate_request(value, rules["fields"])
                for error in nested_errors:
                    all_errors.append(f"{field_name} > {error}")
        else:
            field_errors = check_field(field_name, value, rules)
            all_errors.extend(field_errors)

    return all_errors


# this removes dangerous keys from the incoming data
# hackers sometimes send stuff like __class__ to mess with python internals
def clean_data(data, depth=0):
    dangerous_keys = {"__class__", "__globals__", "__builtins__", "__import__"}

    if depth > 10:
        raise ValueError("Data is nested too deeply — looks suspicious")

    if isinstance(data, dict):
        cleaned = {}
        for key, value in data.items():
            if key in dangerous_keys:
                continue  # skip this key entirely
            cleaned[key] = clean_data(value, depth + 1)
        return cleaned

    if isinstance(data, list):
        return [clean_data(item, depth + 1) for item in data]

    return data  # for strings, numbers, booleans — just return as is


# this is the main function you call in your api
# it combines cleaning + validation into one step
def process_request(data, schema):
    # step 1: clean the data first
    try:
        safe_data = clean_data(data)
    except ValueError as e:
        return {
            "success": False,
            "errors": [str(e)]
        }

    # step 2: validate the cleaned data
    errors = validate_request(safe_data, schema)

    if errors:
        return {
            "success": False,
            "errors": errors
        }

    return {
        "success": True,
        "data": safe_data
    }


# ============================================================
# INTERACTIVE TESTER — run this file and type your test cases
# just do:  python simple_validator.py
# ============================================================

import json
import ast

if __name__ == "__main__":
    print("\n Welcome to the Validator Tester!")
    print("You will paste your data and schema as JSON, then see the result.")
    print("Type 'exit' at any time to quit.\n")

    while True:
        print("─" * 50)

        # step 1: get the data from the user
        print("Step 1 — Paste your data as JSON (single line), then press Enter:")
        raw_data = input("  data> ").strip()
        if raw_data.lower() == "exit":
            print("Bye!")
            break

        # step 2: get the schema from the user
        print("Step 2 — Paste your schema as JSON (single line), then press Enter:")
        raw_schema = input("  schema> ").strip()
        if raw_schema.lower() == "exit":
            print("Bye!")
            break

        # step 3: try to parse and validate
        try:
            try:
                data = json.loads(raw_data)
            except json.JSONDecodeError:
                data = ast.literal_eval(raw_data)

            try:
                schema = json.loads(raw_schema)
            except json.JSONDecodeError:
                schema = ast.literal_eval(raw_schema)

        except Exception as e:
            print(f"\n  Could not read your input: {e}")
            print("  Make sure it is valid JSON or a Python dictionary. Try again.\n")
            continue

        result = process_request(data, schema)

        print()
        if result["success"]:
            print("  RESULT: Validation passed!")
            print(f"  Clean data: {json.dumps(result['data'], indent=4)}")
        else:
            print("  RESULT: Validation failed!")
            for error in result["errors"]:
                print(f"    - {error}")
        print()
