
def validate_source_ids(source_ids, source_mapping):
    valid_ids = []
    used_sources = []

    for source_id in source_ids:

        if source_id not in source_mapping:
            continue

        if source_id in valid_ids:
            continue

        valid_ids.append(source_id)

        source = source_mapping[source_id]

        if source["url"] and not any(
            item["url"] == source["url"]
            for item in used_sources
        ):
            used_sources.append(source)

    return valid_ids, used_sources


source_mapping = {
    "S1": {
        "title": "Kashi Vishwanath Temple",
        "url": "https://example.com/kashi"
    },
    "S2": {
        "title": "Ganga Aarti",
        "url": "https://example.com/aarti"
    }
}

test_ids = ["S1", "S2", "S99", "S1"]

valid_ids, sources = validate_source_ids(
    test_ids,
    source_mapping
)

print("Input IDs:", test_ids)
print("Validated IDs:", valid_ids)
print("Sources:", sources)

assert valid_ids == ["S1", "S2"]
assert len(sources) == 2

print("\nAll source validation tests passed.")
