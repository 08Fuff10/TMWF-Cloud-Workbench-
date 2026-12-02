class TMWF_AdminRoleDefinition
{
	string m_sId;
	int m_iPriority;
	ref array<string> m_Permissions = new array<string>();

	void TMWF_AdminRoleDefinition(string id, int priority)
	{
		m_sId = id;
		m_iPriority = priority;
	}

	TMWF_AdminRoleDefinition AddPermission(string permission)
	{
		if (!permission.IsEmpty() && !m_Permissions.Contains(permission)) m_Permissions.Insert(permission);
		return this;
	}

	bool HasPermission(string permission)
	{
		return m_Permissions.Contains("*") || m_Permissions.Contains(permission);
	}
}
