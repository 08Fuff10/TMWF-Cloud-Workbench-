class TMWF_DiagnosticsService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, int> m_Counters = new map<string, int>();
	protected int m_iStartedTick;

	override string GetId() { return "Diagnostics"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; m_iStartedTick = System.GetTickCount(); return true; }
	override void Shutdown() { m_Counters.Clear(); m_Context = null; }

	void Increment(string counter, int amount = 1) { if (!counter.IsEmpty()) m_Counters.Set(counter, m_Counters.Get(counter) + amount); }
	int GetCounter(string counter) { return m_Counters.Get(counter); }
	int GetUptimeMilliseconds() { return Math.Max(0, System.GetTickCount() - m_iStartedTick); }
	int GetRegisteredServiceCount() { if (!m_Context || !m_Context.GetServices()) return 0; return m_Context.GetServices().Count(); }
}
