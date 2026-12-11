from project import buy_asset, sell_asset, calculate_pnl


def test_calculate_pnl():
    amount, percentage = calculate_pnl(5, 100, 120)
    assert amount == 100
    assert percentage == 20

    amount, percentage = calculate_pnl(4, 200, 150)

    assert amount == -200
    assert percentage == -25


def test_buy_asset():
    balance, portfolio = buy_asset(1000, {}, "bitcoin", 2, 30)
    assert balance == 940
    assert portfolio["bitcoin"]["quantity"] == 2
    assert portfolio["bitcoin"]["avg_cost"] == 30

    balance, portfolio = buy_asset(balance, portfolio, "bitcoin", 2, 50)
    assert balance == 840
    assert portfolio["bitcoin"]["quantity"] == 4
    assert portfolio["bitcoin"]["avg_cost"] == 40


def test_sell_asset():
    balance, portfolio = buy_asset(1000, {}, "bitcoin", 4, 25)

    balance, portfolio = sell_asset(balance, portfolio, "bitcoin", 1, 40)
    assert balance == 940
    assert portfolio["bitcoin"]["quantity"] == 3
    assert portfolio["bitcoin"]["avg_cost"] == 25