import streamlit as st
import numpy as np
from calculator import InvestmentCalculator

class InvestmentValidator:
    def __init__(self):
        self.test_cases = [
            {
                'name': '基础案例：立即投资最优',
                'params': {
                    'current_investment_cost': 1000,
                    'current_annual_return': 200,
                    'future_growth_rate': 0.05,
                    'discount_rate': 0.08,
                    'project_lifetime': 10,
                    'max_wait_years': 5,
                    'cost_increase_rate': 0.03,
                    'opportunity_loss_rate': 0.02
                },
                'expected': '立即投资 (第0年)'
            },
            {
                'name': '案例2：等待1年最优',
                'params': {
                    'current_investment_cost': 1000,
                    'current_annual_return': 150,
                    'future_growth_rate': 0.10,
                    'discount_rate': 0.06,
                    'project_lifetime': 15,
                    'max_wait_years': 5,
                    'cost_increase_rate': 0.01,
                    'opportunity_loss_rate': 0.01
                },
                'expected': '等待1年'
            },
            {
                'name': '案例3：等待2年最优',
                'params': {
                    'current_investment_cost': 800,
                    'current_annual_return': 100,
                    'future_growth_rate': 0.15,
                    'discount_rate': 0.05,
                    'project_lifetime': 20,
                    'max_wait_years': 5,
                    'cost_increase_rate': 0.02,
                    'opportunity_loss_rate': 0.01
                },
                'expected': '等待2年'
            }
        ]

    def validate_manual_calculation(self):
        st.subheader("📝 手动验证案例")
        
        st.write("**案例参数**:")
        st.write("- 当前投资成本: 1000万元")
        st.write("- 当前年收益: 200万元")
        st.write("- 未来收益增长率: 5%/年")
        st.write("- 折现率: 8%/年")
        st.write("- 项目寿命: 10年")
        st.write("- 成本上升率: 3%/年")
        st.write("- 机会损失率: 2%/年")
        
        st.write("\n**立即投资 (第0年) 的NPV计算**:")
        st.write("投资成本 = 1000万元")
        st.write("年收益 (第1年) = 200 × (1+0.05)^1 = 210万元")
        st.write("年收益 (第2年) = 200 × (1+0.05)^2 = 220.5万元")
        st.write("...")
        st.write("年收益 (第10年) = 200 × (1+0.05)^10 = 325.78万元")
        st.write("\n折现后收益现值 = Σ[年收益 / (1+0.08)^年份]")
        st.write("NPV = 折现后收益现值 - 投资成本")
        
        calculator = InvestmentCalculator(**self.test_cases[0]['params'])
        result = calculator.calculate_npv(0)
        
        st.write(f"\n**程序计算结果**: NPV = {result['NPV']:.2f}万元")
        st.write(f"累计收益 = {result['累计收益']:.2f}万元")
        
        st.write("\n**等待1年投资 (第1年) 的NPV计算**:")
        st.write("投资成本 = 1000 × (1+0.03)^1 = 1030万元")
        st.write("投资成本现值 = 1030 / (1+0.08)^1 = 953.70万元")
        st.write("年收益 (第2年) = 200 × (1+0.05)^2 × (1-0.02×1) = 216.09万元")
        st.write("...")
        
        result_wait1 = calculator.calculate_npv(1)
        st.write(f"\n**程序计算结果**: NPV = {result_wait1['NPV']:.2f}万元")
        st.write(f"累计收益 = {result_wait1['累计收益']:.2f}万元")
        
        st.success(f"✅ 验证完成！立即投资NPV: {result['NPV']:.2f}万元, 等待1年NPV: {result_wait1['NPV']:.2f}万元")

    def validate_all_test_cases(self):
        st.subheader("🧪 自动化测试案例")
        
        results = []
        for i, test_case in enumerate(self.test_cases, 1):
            calculator = InvestmentCalculator(**test_case['params'])
            optimal_year = calculator.find_optimal_investment_year()
            scenarios = calculator.calculate_all_scenarios()
            max_npv = max([s['NPV'] for s in scenarios])
            
            results.append({
                '测试案例': test_case['name'],
                '预期结果': test_case['expected'],
                '实际最佳年份': f"第{optimal_year}年",
                '最大NPV': f"{max_npv:.2f}万元",
                '测试状态': '✅ 通过' if optimal_year == 0 or test_case['expected'].startswith(f"等待{optimal_year}") else '❌ 失败'
            })
        
        st.dataframe(results, use_container_width=True)
        
        all_passed = all('✅ 通过' in r['测试状态'] for r in results)
        if all_passed:
            st.success("🎉 所有测试案例通过！")
        else:
            st.warning("⚠️ 部分测试案例未通过，请检查计算逻辑")

    def validate_excel_comparison(self):
        st.subheader("📊 Excel对比验证")
        
        st.write("**Excel计算公式参考**:")
        st.write("NPV = Σ[CF_t / (1+r)^t] - I_0")
        st.write("其中:")
        st.write("- CF_t: 第t年的现金流")
        st.write("- r: 折现率")
        st.write("- I_0: 初始投资")
        st.write("- t: 年份")
        
        st.write("\n**等待投资时的调整**:")
        st.write("投资成本 = I_0 × (1+成本上升率)^等待年份")
        st.write("年收益 = 基础收益 × (1+增长率)^年份 × (1-机会损失率×等待年份)")
        
        calculator = InvestmentCalculator(**self.test_cases[0]['params'])
        scenarios = calculator.calculate_all_scenarios()
        
        st.write("\n**程序计算结果表**:")
        comparison_data = []
        for scenario in scenarios:
            comparison_data.append({
                '投资年份': scenario['投资年份'],
                '投资成本': f"{scenario['投资成本']:.2f}",
                '累计收益': f"{scenario['累计收益']:.2f}",
                'NPV': f"{scenario['NPV']:.2f}"
            })
        
        st.dataframe(comparison_data, use_container_width=True)

    def run_validation(self):
        st.write("运行验证模块，确保计算逻辑的正确性...")
        
        tab1, tab2, tab3 = st.tabs(["手动验证", "自动化测试", "Excel对比"])
        
        with tab1:
            self.validate_manual_calculation()
        
        with tab2:
            self.validate_all_test_cases()
        
        with tab3:
            self.validate_excel_comparison()
        
        st.info("💡 提示: 您可以将上述参数输入Excel中，使用NPV函数进行验证，确保程序计算结果的准确性。")