class TMWF_ScenarioPlan
{
	protected int m_iVersion;
	protected ref array<ref TMWF_ScenarioDirective> m_Directives = {};

	void SetVersion(int version) { m_iVersion = version; }
	int GetVersion() { return m_iVersion; }
	void Add(TMWF_ScenarioDirective directive) { if (directive) m_Directives.Insert(directive); }
	array<ref TMWF_ScenarioDirective> GetDirectives() { return m_Directives; }
	int Count() { return m_Directives.Count(); }
}
