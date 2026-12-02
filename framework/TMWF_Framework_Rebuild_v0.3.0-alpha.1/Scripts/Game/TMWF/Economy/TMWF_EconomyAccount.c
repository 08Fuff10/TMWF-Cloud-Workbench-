class TMWF_EconomyAccount
{
	protected string m_Id;
	protected ref map<int, int> m_Amounts = new map<int, int>();
	void TMWF_EconomyAccount(string id) { m_Id = id; }
	string GetId() { return m_Id; }
	int Get(TMWF_EResourceKind kind) { return m_Amounts.Get(kind); }
	void Set(TMWF_EResourceKind kind, int amount) { if (amount < 0) amount = 0; m_Amounts.Set(kind, amount); }
}
