import streamlit as st
import numpy as np
import pandas as pd
from calculator import InvestmentCalculator
from visualizer import InvestmentVisualizer
from validator import InvestmentValidator

st.set_page_config(page_title="投资时机决策模拟器", layout="wide")

st.title("💰 投资时机决策模拟器")
st.markdown("""
帮助您判断一个项目应当现在投资，还是等待几年后再投资。
""")

st.sidebar.header("📊 输入参数")

with st.sidebar.expander("基础参数", expanded=True):
    current_investment_cost = st.number_input("当前投资成本 (万元)", min_value=0.0, value=1000.0, step=10.0)
    current_annual_return = st.number_input("当前年收益 (万元)", min_value=0.0, value=200.0, step=10.0)
    future_growth_rate = st.number_input("未来收益增长率 (%)", min_value=0.0, max_value=100.0, value=5.0, step=0.5)
    discount_rate = st.number_input("折现率 (%)", min_value=0.0, max_value=50.0, value=8.0, step=0.5)
    project_lifetime = st.number_input("项目寿命 (年)", min_value=1, max_value=50, value=10, step=1)

with st.sidebar.expander("等待参数", expanded=True):
    max_wait_years = st.number_input("最大等待年限 (年)", min_value=0, max_value=20, value=5, step=1)
    cost_increase_rate = st.number_input("等待导致的成本上升率 (%/年)", min_value=0.0, max_value=50.0, value=3.0, step=0.5)
    opportunity_loss_rate = st.number_input("机会损失率 (%/年)", min_value=0.0, max_value=50.0, value=2.0, step=0.5)

with st.sidebar.expander("高级选项", expanded=False):
    growth_decline_rate = st.checkbox("收益增长率逐年下降", value=False)
    cost_increase_yearly = st.checkbox("投资成本逐年上升", value=False)
    market_window_loss = st.checkbox("等待太久会失去市场窗口", value=False)
    early_investment_bonus = st.checkbox("提前投资可获得市场占有率收益", value=False)
    
    if growth_decline_rate:
        growth_decline_amount = st.number_input("增长率年下降量 (%/年)", min_value=0.0, max_value=10.0, value=0.5, step=0.1)
    else:
        growth_decline_amount = 0.0
    
    if cost_increase_yearly:
        cost_increase_yearly_rate = st.number_input("成本年上升率 (%/年)", min_value=0.0, max_value=20.0, value=2.0, step=0.5)
    else:
        cost_increase_yearly_rate = 0.0
    
    if market_window_loss:
        market_window_years = st.number_input("市场窗口期 (年)", min_value=1, max_value=20, value=8, step=1)
    else:
        market_window_years = 20
    
    if early_investment_bonus:
        early_bonus_rate = st.number_input("提前投资收益率加成 (%/年)", min_value=0.0, max_value=20.0, value=1.0, step=0.5)
    else:
        early_bonus_rate = 0.0

calculator = InvestmentCalculator(
    current_investment_cost=current_investment_cost,
    current_annual_return=current_annual_return,
    future_growth_rate=future_growth_rate / 100,
    discount_rate=discount_rate / 100,
    project_lifetime=project_lifetime,
    max_wait_years=max_wait_years,
    cost_increase_rate=cost_increase_rate / 100,
    opportunity_loss_rate=opportunity_loss_rate / 100,
    growth_decline_rate=growth_decline_amount / 100,
    cost_increase_yearly_rate=cost_increase_yearly_rate / 100,
    market_window_years=market_window_years,
    early_bonus_rate=early_bonus_rate / 100
)

results = calculator.calculate_all_scenarios()

visualizer = InvestmentVisualizer()

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📈 NPV随等待时间变化曲线")
    visualizer.plot_npv_curve(results)

with col2:
    st.subheader("📊 投资时点分析")
    visualizer.plot_investment_timing(results)

st.subheader("📋 详细计算结果")
df = pd.DataFrame(results)
df['投资年份'] = df['投资年份'].astype(int)
df['NPV'] = df['NPV'].round(2)
df['累计收益'] = df['累计收益'].round(2)
df['累计成本'] = df['累计成本'].round(2)
st.dataframe(df, use_container_width=True)

st.subheader("🎯 决策建议")
best_year = results[np.argmax([r['NPV'] for r in results])]['投资年份']
max_npv = max([r['NPV'] for r in results])
current_npv = results[0]['NPV']

st.info(f"""
**最佳投资时点**: 第 {best_year} 年后投资

**分析结果**:
- 现在投资 (第0年) 的NPV: {current_npv:.2f} 万元
- 最佳投资时点 (第{best_year}年) 的NPV: {max_npv:.2f} 万元
- NPV差异: {max_npv - current_npv:.2f} 万元
""")

if best_year == 0:
    st.success("💡 建议: **立即投资**！现在投资可以获得最高的净现值。")
else:
    st.warning(f"💡 建议: **等待 {best_year} 年后再投资**！等待可以获得更高的净现值。")

st.subheader("💵 最佳投资时点现金流分析")
best_scenario = results[np.argmax([r['NPV'] for r in results])]
visualizer.plot_cash_flow_diagram(best_scenario['投资年份'], best_scenario['净现金流列表'], discount_rate / 100)

st.subheader("🔍 敏感性分析")
st.write("不同折现率下的推荐变化")

discount_rates = np.array([0.05, 0.08, 0.10, 0.12, 0.15])
sensitivity_results = []

for dr in discount_rates:
    calc = InvestmentCalculator(
        current_investment_cost=current_investment_cost,
        current_annual_return=current_annual_return,
        future_growth_rate=future_growth_rate / 100,
        discount_rate=dr,
        project_lifetime=project_lifetime,
        max_wait_years=max_wait_years,
        cost_increase_rate=cost_increase_rate / 100,
        opportunity_loss_rate=opportunity_loss_rate / 100,
        growth_decline_rate=growth_decline_amount / 100,
        cost_increase_yearly_rate=cost_increase_yearly_rate / 100,
        market_window_years=market_window_years,
        early_bonus_rate=early_bonus_rate / 100
    )
    res = calc.calculate_all_scenarios()
    best_idx = np.argmax([r['NPV'] for r in res])
    sensitivity_results.append({
        '折现率': f"{dr*100:.1f}%",
        '最佳投资年份': res[best_idx]['投资年份'],
        '最大NPV': res[best_idx]['NPV']
    })

sensitivity_df = pd.DataFrame(sensitivity_results)
st.dataframe(sensitivity_df, use_container_width=True)

visualizer.plot_sensitivity_analysis(sensitivity_df)

with st.expander("🧪 验证模块"):
    st.write("使用标准案例验证计算逻辑的正确性")
    validator = InvestmentValidator()
    validator.run_validation()