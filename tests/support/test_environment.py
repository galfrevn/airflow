from runtime import environment


def test_the_new_name_wins_when_both_are_set():
    both = {"AIRFLOW_BRAIN": "local", "CHE_BRAIN": "openrouter"}

    assert environment.variable("BRAIN", both) == "local"


def test_the_older_name_still_works_alone():
    assert environment.variable("BRAIN", {"CHE_BRAIN": "openrouter"}) == "openrouter"


def test_an_unset_variable_is_none():
    assert environment.variable("BRAIN", {}) is None


def test_the_new_name_set_to_nothing_still_wins_as_in_the_mac_client():
    both = {"AIRFLOW_LOG": "", "CHE_LOG": "full"}

    assert environment.variable("LOG", both) == ""


def test_the_process_environment_is_read_when_no_mapping_is_given(monkeypatch):
    monkeypatch.delenv("AIRFLOW_TRACE", raising=False)
    monkeypatch.setenv("CHE_TRACE", "/tmp/trace")

    assert environment.variable("TRACE") == "/tmp/trace"


def test_the_freefall_name_still_works_alone():
    assert environment.variable("CLOUD", {"FREEFALL_CLOUD": "0"}) == "0"


def test_the_names_are_tried_newest_first():
    every_name = {"CHE_CLOUD": "oldest", "FREEFALL_CLOUD": "old", "AIRFLOW_CLOUD": "new"}

    assert environment.variable("CLOUD", every_name) == "new"
    del every_name["AIRFLOW_CLOUD"]
    assert environment.variable("CLOUD", every_name) == "old"


def test_a_newer_name_set_to_nothing_wins_over_every_older_one():
    assert environment.variable("LOG", {"AIRFLOW_LOG": "", "FREEFALL_LOG": "full", "CHE_LOG": "full"}) == ""
    assert environment.variable("LOG", {"FREEFALL_LOG": "", "CHE_LOG": "full"}) == ""
