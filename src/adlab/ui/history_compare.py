"""Compare saved aggregate results without re-running models or simulations."""
import pandas as pd
import streamlit as st


def summarize(kind, run):
    row = {"实验": f"#{run.id}", "保存时间": run.created_at}
    if kind == "ab":
        r = run.result
        row.update({"B−A（百分点）": 100 * (r["b_rate"] - r["a_rate"]),
                    "指标": "CTR" if r["primary_metric"] == "ctr" else "每用户转化率",
                    "A 组 (%)": 100 * r["a_rate"], "B 组 (%)": 100 * r["b_rate"],
                    "p 值": r["p_value"], "α": r["alpha"],
                    "组内差异显著": "是" if r["significant"] else "否"})
    elif kind == "auction":
        row.update({f"{name} 期望收入": outcome["platform_revenue"]
                    for name, outcome in run.results.items()})
        row["广告主数"] = len(run.inputs["bidders"])
    elif kind == "ctr":
        metrics = run.summary["test_metrics"]
        row.update({"AUC-ROC": metrics["auc_roc"], "Log Loss": metrics["log_loss"],
                    "模型": run.summary["selected_model"]})
    elif kind == "budget":
        plan = run.results["optimized"]
        row.update({"预测转化": plan["predicted_conversions"], "预测收入": plan["predicted_revenue"],
                    "预算": run.inputs["total_budget"], "实际分配": plan["total_spend"],
                    "预测 CPA": plan["predicted_cpa"], "预测 ROAS": plan["predicted_roas"],
                    "目标": run.inputs["objective"]})
    return row


def compare(kind, runs):
    if len(runs) < 2:
        return
    by_id = {r.id: r for r in runs}
    ids = st.multiselect("选择实验记录", list(by_id), default=list(by_id)[:2],
                         format_func=lambda i: f"#{i} · {by_id[i].created_at}", key=f"runs_{kind}")
    if len(ids) < 2:
        st.caption("至少选择两条记录即可对比。")
        return
    selected = [by_id[i] for i in ids]
    frame = pd.DataFrame([summarize(kind, r) for r in selected])
    st.dataframe(frame, hide_index=True, width="stretch")
    mixed = ((kind == "ab" and frame["指标"].nunique() > 1)
             or (kind == "ctr" and any(r.config != selected[0].config for r in selected))
             or (kind == "budget" and frame["目标"].nunique() > 1))
    if mixed:
        st.warning("所选实验的指标、目标或数据配置不同。请核对条件后再比较。")
    else:
        metrics = frame.select_dtypes("number").columns.tolist()
        if metrics:
            metric = st.selectbox("图表指标", metrics, key=f"metric_{kind}")
            values = frame.set_index("实验")[metric].dropna()
            if len(values) >= 2:
                st.bar_chart(values, height=220)
            else:
                st.caption("该指标有效记录不足两条，缺失值已略过。")
    st.caption({"ab": "p 值仅检验各次实验内部的 A、B 差异。跨实验比较请核对人群与周期。",
                "ctr": "AUC-ROC 越高越好，Log Loss 越低越好。请核对测试集与随机种子。",
                "auction": "期望收入受出价和广告位影响。比较机制时请保持这些条件一致。",
                "budget": "这里展示模型预测。比较投放效率时请同时核对预算与渠道。"}[kind])
    st.download_button("导出对比 CSV", frame.to_csv(index=False).encode("utf-8-sig"),
                       f"adlab-{kind}.csv", "text/csv", key=f"csv_{kind}")
