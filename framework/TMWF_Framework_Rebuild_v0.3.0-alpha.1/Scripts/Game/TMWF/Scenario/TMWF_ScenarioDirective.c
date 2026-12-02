class TMWF_ScenarioDirective
{
	protected string m_sType;
	protected ref array<string> m_Fields = {};

	void TMWF_ScenarioDirective(string type, array<string> fields)
	{
		m_sType = type;
		if (fields)
		{
			foreach (string field : fields)
				m_Fields.Insert(field);
		}
	}

	string GetType() { return m_sType; }
	int GetFieldCount() { return m_Fields.Count(); }
	string GetField(int index)
	{
		if (index < 0 || index >= m_Fields.Count())
			return string.Empty;
		return m_Fields[index];
	}
}
