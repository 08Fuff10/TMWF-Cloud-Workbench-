class TMWF_Version
{
	static const int MAJOR = 0;
	static const int MINOR = 3;
	static const int PATCH = 0;
	static const string PRERELEASE = "alpha.1";

	static const int API = 2;
	static const int NETWORK_PROTOCOL = 1;
	static const int CONFIG_VERSION = 3;
	static const int SAVE_VERSION = 2;
	static const int SCENARIO_SPEC_VERSION = 1;
	static const int SCENARIO_PLAN_VERSION = 1;

	static string GetVersionString()
	{
		return MAJOR.ToString() + "." + MINOR.ToString() + "." + PATCH.ToString() + "-" + PRERELEASE;
	}
}
