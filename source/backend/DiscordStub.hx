package backend;

class DiscordStub
{
	public static var isInitialized:Bool = false;
	public static var discordName:String = "None";
	public static function prepare():Void {}
	public static function shutdown():Void {}
	public static function resetClientID():Void {}
	public static function changePresence(?a:Dynamic, ?b:Dynamic, ?c:Dynamic, ?d:Dynamic, ?e:Dynamic, ?f:Dynamic):Void {}
}
