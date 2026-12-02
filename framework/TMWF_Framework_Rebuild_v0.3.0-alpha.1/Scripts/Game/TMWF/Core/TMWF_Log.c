class TMWF_Log
{
	protected static bool s_bDebugEnabled = false;

	static void SetDebugEnabled(bool enabled)
	{
		s_bDebugEnabled = enabled;
	}

	static void Debug(string category, string message)
	{
		if (!s_bDebugEnabled)
			return;

		Print(Format(category, "DEBUG", message), LogLevel.NORMAL);
	}

	static void Info(string category, string message)
	{
		Print(Format(category, "INFO", message), LogLevel.NORMAL);
	}

	static void Warning(string category, string message)
	{
		Print(Format(category, "WARNING", message), LogLevel.WARNING);
	}

	static void Error(string category, string message)
	{
		Print(Format(category, "ERROR", message), LogLevel.ERROR);
	}

	protected static string Format(string category, string level, string message)
	{
		return "[TMWF][" + category + "][" + level + "] " + message;
	}
}
