def get_yearly_contributions(config):
    monthly_salary = config['experiment_config']['salaries']
    monthly_expenses = config['experiment_config']['monthly_expenses']
    monthly_expenses['self_401K_deposit'] = config['experiment_config']['annual_contributions']['self_401K']/12
    monthly_expenses['spouse_401K_deposit'] = config['experiment_config']['annual_contributions']['spouse_401K']/12
    monthly_expenses['excess_401K_deposit'] = config['experiment_config']['annual_contributions']['excess_401K']/12
    

    monthly_savings = max(sum(monthly_salary.values()) -  sum(monthly_expenses.values()),0)
    print(f"monthly_savings :$$  "+str(monthly_savings))
    yearly_savings_threshold = config['yearly_savings_threshold']
    yearly_savings = min(monthly_savings * 12, yearly_savings_threshold)
    # yearly_savings = monthly_savings * 12
    print(f"yearly_savings :$$  "+str(yearly_savings))
    yearly_contributions = {}
    k401_contribution = {}
    k401_contribution['spouse_401K'] = config['experiment_config']['annual_contributions']['spouse_401K']
    k401_contribution['self_401K'] =  config['experiment_config']['annual_contributions']['self_401K']
    k401_contribution['employer_401K'] = config['experiment_config']['annual_contributions']['employer_401K']
    k401_contribution['excess_401K'] = config['experiment_config']['annual_contributions']['excess_401K']
    yearly_contributions['401K'] = sum(k401_contribution.values())
    yearly_contributions['yearly_savings'] = yearly_savings
    # yearly_contributions['yearly_savings'] = yearly_savings + config['experiment_config']['annual_contributions']['bonus_leftover']
    # yearly_contributions['bonus_leftover'] = config['experiment_config']['annual_contributions']['bonus_leftover']

    initial_contribution = {}
    initial_contribution['self_401K'] = config['experiment_config']['one_time']['self_401K']
    initial_contribution['spouse_401K'] = config['experiment_config']['one_time']['spouse_401K']
    initial_contribution['index_fund'] = config['experiment_config']['one_time']['index_fund']
    initial_contribution['stocks'] = config['experiment_config']['one_time']['stocks']

    print("===================yearly_contributions===========================")
    print(yearly_contributions)

    print("===================initial_contribution===========================")
    print(initial_contribution)

    

    return yearly_contributions, initial_contribution