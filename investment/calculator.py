import numpy as np
from typing import List, Dict

class InvestmentCalculator:
    def __init__(self, current_investment_cost: float, current_annual_return: float,
                 future_growth_rate: float, discount_rate: float, project_lifetime: int,
                 max_wait_years: int, cost_increase_rate: float, opportunity_loss_rate: float,
                 growth_decline_rate: float = 0.0, cost_increase_yearly_rate: float = 0.0,
                 market_window_years: int = 20, early_bonus_rate: float = 0.0):
        self.current_investment_cost = current_investment_cost
        self.current_annual_return = current_annual_return
        self.future_growth_rate = future_growth_rate
        self.discount_rate = discount_rate
        self.project_lifetime = project_lifetime
        self.max_wait_years = max_wait_years
        self.cost_increase_rate = cost_increase_rate
        self.opportunity_loss_rate = opportunity_loss_rate
        self.growth_decline_rate = growth_decline_rate
        self.cost_increase_yearly_rate = cost_increase_yearly_rate
        self.market_window_years = market_window_years
        self.early_bonus_rate = early_bonus_rate

    def calculate_npv(self, investment_year: int) -> Dict:
        if investment_year > self.market_window_years:
            return {
                '投资年份': investment_year,
                'NPV': -float('inf'),
                '累计收益': 0,
                '累计成本': 0,
                '投资成本': 0,
                '年收益率': 0
            }

        effective_cost = self.current_investment_cost * (1 + self.cost_increase_rate) ** investment_year
        
        if self.cost_increase_yearly_rate > 0:
            effective_cost *= (1 + self.cost_increase_yearly_rate) ** investment_year

        effective_growth_rate = self.future_growth_rate - self.growth_decline_rate * investment_year
        effective_growth_rate = max(effective_growth_rate, 0)

        if self.early_bonus_rate > 0 and investment_year == 0:
            effective_growth_rate += self.early_bonus_rate

        cash_flows = []
        for year in range(1, self.project_lifetime + 1):
            base_return = self.current_annual_return * (1 + effective_growth_rate) ** year
            opportunity_loss = base_return * self.opportunity_loss_rate * investment_year
            net_return = base_return - opportunity_loss
            cash_flows.append(net_return)

        discounted_flows = []
        for i, flow in enumerate(cash_flows):
            total_years = investment_year + i + 1
            discounted_flow = flow / ((1 + self.discount_rate) ** total_years)
            discounted_flows.append(discounted_flow)

        npv = sum(discounted_flows) - effective_cost / ((1 + self.discount_rate) ** investment_year)
        total_return = sum(cash_flows)
        total_cost = effective_cost

        return {
            '投资年份': investment_year,
            'NPV': npv,
            '累计收益': total_return,
            '累计成本': total_cost,
            '投资成本': effective_cost,
            '年收益率': effective_growth_rate,
            '净现金流列表': cash_flows
        }

    def calculate_all_scenarios(self) -> List[Dict]:
        results = []
        for year in range(self.max_wait_years + 1):
            result = self.calculate_npv(year)
            results.append(result)
        return results

    def find_optimal_investment_year(self) -> int:
        results = self.calculate_all_scenarios()
        valid_results = [r for r in results if r['NPV'] != -float('inf')]
        if not valid_results:
            return 0
        best_result = max(valid_results, key=lambda x: x['NPV'])
        return best_result['投资年份']