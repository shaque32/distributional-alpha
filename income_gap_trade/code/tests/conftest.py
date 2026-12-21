import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import synth, pipeline
from guard import LabelStore


def _world(planted):
    cal = synth.make_calendar()
    survey = synth.make_survey(seed=1, missing_ref=("2016-05",), missing_lh=("2017-02",))
    events = synth.make_events(seed=2, cal=cal)
    prep = pipeline.prepare(survey, events, cal)
    store = LabelStore.from_synthetic(synth.make_labels(prep["rows"], planted=planted, seed=11), prep["seal"])
    return prep, store, pipeline.evaluate(prep, store)


@pytest.fixture(scope="session")
def world_planted():
    return _world(True)


@pytest.fixture(scope="session")
def world_null():
    return _world(False)
