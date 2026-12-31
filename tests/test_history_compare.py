from streamlit.testing.v1 import AppTest


def render():
    from adlab.data.records import SavedRun
    from adlab.ui.history_compare import compare
    runs = [SavedRun(i, "2026", {}, dict(primary_metric=metric, a_rate=.05, b_rate=.04,
            alpha=.05, significant=False, p_value=.3)) for i, metric in
            enumerate(["ctr", "ctr", "conversion_per_user"], 1)]
    compare("ab", runs)


def test_comparison():
    app = AppTest.from_function(render, default_timeout=20).run()
    assert not app.exception
    assert abs(app.dataframe[0].value.iloc[0]["B−A（百分点）"] + 1) < 1e-8
    app.multiselect[0].set_value([1, 3]).run()
    assert app.warning and not app.selectbox
    app.multiselect[0].set_value([]).run()
    assert not app.exception and not app.dataframe


def render_other_modules():
    from adlab.data.records import SavedAuctionRun, SavedCTRRun, SavedBudgetRun
    from adlab.ui.history_compare import compare
    compare("auction", [SavedAuctionRun(i, "today", {"bidders": [1, 2]},
                        {"GSP": {"platform_revenue": i}}) for i in (1, 2)])
    compare("ctr", [SavedCTRRun(i, "today", {"seed": 42},
                    {"selected_model": "LR", "test_metrics": {"auc_roc": .81, "log_loss": .3}})
                    for i in (1, 2)])
    compare("budget", [SavedBudgetRun(i, "today", {"objective": "revenue", "total_budget": 100},
                       {"optimized": dict(predicted_conversions=i, predicted_revenue=50,
                                          total_spend=90, predicted_cpa=None, predicted_roas=.5)})
                       for i in (1, 2)])


def test_other_modules():
    app = AppTest.from_function(render_other_modules, default_timeout=20).run()
    assert not app.exception
    assert len(app.get("download_button")) == 3
    assert app.dataframe[0].value.iloc[1]["GSP 期望收入"] == 2
    assert app.dataframe[1].value.iloc[0]["AUC-ROC"] == .81
    assert app.dataframe[2].value.iloc[1]["预测转化"] == 2
