from pathlib import Path

import pytest

from lusoenergia.config import DIR_RAW, NOME_FICHEIRO_BRUTO

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest
APP = Path(__file__).resolve().parents[1] / "app" / "dashboard.py"


@pytest.mark.skipif(not (DIR_RAW / NOME_FICHEIRO_BRUTO).exists() and not list(DIR_RAW.glob("*.zip")),
                    reason="dados brutos não descarregados")
def test_dashboard_corre_sem_erros():
    at = AppTest.from_file(str(APP), default_timeout=900).run()
    assert not at.exception
    valores = {m.label: m.value for m in at.metric}
    assert valores["Alarmes"] == "146"
    assert valores["Leituras válidas"] == "787 473"
