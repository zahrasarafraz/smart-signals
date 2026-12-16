import pandas as pd
import streamlit as st
from traffic_sim import SCENARIOS
from optimiser import optimise

st.set_page_config(page_title="Smart Signals", page_icon="🚦")
st.title("🚦 Smart Signals")
st.write("Find traffic light timings that make cars wait less, "
         "on a model city of 9 intersections.")

scenario = st.sidebar.selectbox("Traffic scenario", list(SCENARIOS))
population = st.sidebar.slider("Plans per generation", 10, 60, 30, 10)
generations = st.sidebar.slider("Generations", 5, 60, 30, 5)

if st.sidebar.button("Optimise lights", type="primary"):
    bar = st.progress(0.0, "Evolving timing plans…")
    out = optimise(scenario, population, generations,
                   progress=lambda f: bar.progress(f, "Evolving timing plans…"))
    bar.progress(1.0, "Done")
    st.session_state.out = (scenario, out)

if "out" not in st.session_state:
    st.info("Choose a scenario, then press Optimise lights.")
else:
    name, out = st.session_state.out
    res = out["results"]
    st.subheader(f"Average wait per car: {name}")
    for col, (method, wait) in zip(st.columns(3), res.items()):
        change = wait - res["Fixed timing"]
        col.metric(method, f"{wait:.1f} s",
                   None if method == "Fixed timing" else f"{change:+.1f} s",
                   delta_color="inverse")
    st.bar_chart(pd.Series(res, name="Seconds"))
    st.subheader("Learning over generations (training traffic)")
    st.line_chart(pd.Series(out["history"], name="Best average wait (s)"))
    st.subheader("Best timings found (seconds)")
    best = out["plans"]["Genetic algorithm"]
    st.dataframe(pd.DataFrame(
        [best[i:i + 3] for i in range(0, 27, 3)],
        columns=["North–south green", "East–west green", "Offset"],
        index=[f"Row {r}, column {c}" for r in (1, 2, 3) for c in (1, 2, 3)]))
    st.caption("A simplified model: results do not predict real roads.")
