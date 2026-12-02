class TMWF_EconomyService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_EconomyAccount> m_Accounts = new map<string, ref TMWF_EconomyAccount>();
	protected ref map<string, ref TMWF_SupplyRoute> m_Routes = new map<string, ref TMWF_SupplyRoute>();
	protected int m_iDefaultStartingSupplies;
	protected bool m_bEnabled;

	override string GetId() { return "Economy"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableEconomy; if (cfg) m_iDefaultStartingSupplies = cfg.m_iDefaultStartingSupplies; return true; }
	override void Shutdown() { m_Accounts.Clear(); m_Routes.Clear(); m_Context = null; }

	TMWF_EconomyAccount EnsureAccount(string id)
	{
		if (id.IsEmpty()) return null; TMWF_EconomyAccount account = m_Accounts.Get(id); if (account) return account;
		account = new TMWF_EconomyAccount(id); account.Set(TMWF_EResourceKind.SUPPLIES, m_iDefaultStartingSupplies); m_Accounts.Insert(id, account); return account;
	}

	int GetAmount(string accountId, TMWF_EResourceKind kind) { TMWF_EconomyAccount account = EnsureAccount(accountId); return account ? account.Get(kind) : 0; }

	bool Add(string accountId, TMWF_EResourceKind kind, int amount)
	{
		if (!m_bEnabled || amount == 0) return false; TMWF_EconomyAccount account = EnsureAccount(accountId); if (!account) return false;
		int before = account.Get(kind); int after = before + amount; if (after < 0) after = 0; account.Set(kind, after); Publish(accountId, kind, before, after); return true;
	}

	bool Consume(string accountId, TMWF_EResourceKind kind, int amount)
	{
		if (amount < 0) return false; TMWF_EconomyAccount account = EnsureAccount(accountId); if (!account || account.Get(kind) < amount) return false;
		int before = account.Get(kind); account.Set(kind, before - amount); Publish(accountId, kind, before, before - amount); return true;
	}

	bool Transfer(string fromAccountId, string toAccountId, TMWF_EResourceKind kind, int amount)
	{
		if (!Consume(fromAccountId, kind, amount)) return false; if (!Add(toAccountId, kind, amount)) { Add(fromAccountId, kind, amount); return false; } return true;
	}

	bool RegisterRoute(TMWF_SupplyRoute route)
	{
		if (!route || route.GetId().IsEmpty() || m_Routes.Contains(route.GetId())) return false; m_Routes.Insert(route.GetId(), route); return true;
	}

	bool ProcessRoute(string routeId, TMWF_EResourceKind kind, int requestedAmount)
	{
		TMWF_SupplyRoute route = m_Routes.Get(routeId); if (!route || !route.IsEnabled() || requestedAmount <= 0) return false;
		int amount = requestedAmount; if (amount > route.GetCapacityPerTick()) amount = route.GetCapacityPerTick();
		return Transfer(route.GetSourceAccountId(), route.GetTargetAccountId(), kind, amount);
	}

	protected void Publish(string id, TMWF_EResourceKind kind, int before, int after)
	{
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishResourceChanged(id, kind, before, after);
	}
}
