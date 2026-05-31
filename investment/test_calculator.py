from calculator import InvestmentCalculator

def test_basic_calculation():
    print("测试基础计算功能...")
    
    calculator = InvestmentCalculator(
        current_investment_cost=1000,
        current_annual_return=200,
        future_growth_rate=0.05,
        discount_rate=0.08,
        project_lifetime=10,
        max_wait_years=5,
        cost_increase_rate=0.03,
        opportunity_loss_rate=0.02
    )
    
    result = calculator.calculate_npv(0)
    print(f"立即投资 (第0年) 的结果:")
    print(f"  NPV: {result['NPV']:.2f}万元")
    print(f"  累计收益: {result['累计收益']:.2f}万元")
    print(f"  累计成本: {result['累计成本']:.2f}万元")
    
    result_wait1 = calculator.calculate_npv(1)
    print(f"\n等待1年投资的结果:")
    print(f"  NPV: {result_wait1['NPV']:.2f}万元")
    print(f"  累计收益: {result_wait1['累计收益']:.2f}万元")
    print(f"  累计成本: {result_wait1['累计成本']:.2f}万元")
    
    scenarios = calculator.calculate_all_scenarios()
    print(f"\n所有投资时点的NPV:")
    for scenario in scenarios:
        print(f"  第{scenario['投资年份']}年: NPV = {scenario['NPV']:.2f}万元")
    
    optimal_year = calculator.find_optimal_investment_year()
    max_npv = max([s['NPV'] for s in scenarios])
    print(f"\n最佳投资时点: 第{optimal_year}年")
    print(f"最大NPV: {max_npv:.2f}万元")

def test_advanced_features():
    print("\n\n测试高级功能...")
    
    calculator = InvestmentCalculator(
        current_investment_cost=800,
        current_annual_return=100,
        future_growth_rate=0.15,
        discount_rate=0.05,
        project_lifetime=20,
        max_wait_years=5,
        cost_increase_rate=0.02,
        opportunity_loss_rate=0.01,
        growth_decline_rate=0.01,
        cost_increase_yearly_rate=0.02,
        market_window_years=8,
        early_bonus_rate=0.01
    )
    
    scenarios = calculator.calculate_all_scenarios()
    print(f"启用高级功能后的投资时点分析:")
    for scenario in scenarios:
        if scenario['NPV'] != -float('inf'):
            print(f"  第{scenario['投资年份']}年: NPV = {scenario['NPV']:.2f}万元, "
                  f"收益率 = {scenario['年收益率']*100:.2f}%")
        else:
            print(f"  第{scenario['投资年份']}年: 超出市场窗口期")
    
    optimal_year = calculator.find_optimal_investment_year()
    print(f"\n最佳投资时点: 第{optimal_year}年")

if __name__ == "__main__":
    test_basic_calculation()
    test_advanced_features()
    print("\n✅ 所有测试完成！")