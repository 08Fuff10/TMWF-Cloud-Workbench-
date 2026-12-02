class TMWF_PersistentState
{
	int m_iSaveVersion = TMWF_Version.SAVE_VERSION;
	int m_iConfigVersion = TMWF_Version.CONFIG_VERSION;
	ref array<ref TMWF_PersistentPlayerRecord> m_Players = new array<ref TMWF_PersistentPlayerRecord>();
	ref array<string> m_DirtyDomains = new array<string>();

	void MarkDirty(string domain)
	{
		if (domain.IsEmpty()) return;
		if (m_DirtyDomains.Contains(domain)) return;
		m_DirtyDomains.Insert(domain);
	}

	void ClearDirty() { m_DirtyDomains.Clear(); }
	bool IsDirty() { return !m_DirtyDomains.IsEmpty(); }
}
