package backend.windows;

#if windows
//taken from Wednesday Infidelity cus lunar allowed it lmao !! (https://twitter.com/lunarcleint/status/1573550933530681344)
class CppAPI
{
	#if cpp
	public static function obtainRAM():Int
	{
		return WindowsData.obtainRAM();
	}

	public static function darkMode()
	{
		WindowsData.setWindowColorMode(DARK);

		// thank you memehovy for helping me fixing this love you no homo
        lime.app.Application.current.window.borderless = true;
		lime.app.Application.current.window.borderless = false;
	}

	public static function lightMode()
	{
		WindowsData.setWindowColorMode(LIGHT);
	}

    public static function sendNotification(title:String, desc:String)
    {
        WindowsSystem.sendNotification(title, desc);
    }

    public static function setWindowIcon(file:String)
    {
        lime.app.Application.current.window.setIcon(lime.graphics.Image.fromFile('${Paths.image('appIcons/$file')}'));
    }

	public static function setWindowOppacity(a:Float)
	{
		WindowsData.setWindowAlpha(a);
	}

	public static function _setWindowLayered()
	{
		WindowsData._setWindowLayered();
	}

	public static function hideTaskbar()
	{
		WindowsData.hideTaskbar();
	}
	
	public static function restoreTaskbar()
	{
		WindowsData.restoreTaskbar();
	}
	
	public static function hideWindows()
	{
		WindowsData.hideWindows();
	}
	
	public static function restoreWindows()
	{
		WindowsData.restoreWindows();
	}

	public static function shakeWindows(s:Int, n:Int)
	{
		WindowsData.shakeWindows(s, n);
	}
	#end
}
#else
class CppAPI
{
	public static function obtainRAM():Int { return 0; }
	public static function darkMode() {  }
	public static function lightMode() {  }
	public static function sendNotification(title:String, desc:String) {  }
	public static function setWindowIcon(file:String) {  }
	public static function setWindowOppacity(a:Float) {  }
	public static function _setWindowLayered() {  }
	public static function hideTaskbar() {  }
	public static function restoreTaskbar() {  }
	public static function hideWindows() {  }
	public static function restoreWindows() {  }
	public static function shakeWindows(s:Int, n:Int) {  }
}
#end
