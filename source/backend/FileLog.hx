package backend;

#if sys
import sys.FileSystem;
import sys.io.File;
#end

class FileLog
{
	public static var path:String = null;

	public static function init():Void
	{
		#if sys
		var dirs:Array<String> = [];
		#if mobile
		try { dirs.push(mobile.backend.StorageUtil.getStorageDirectory()); } catch (e:Dynamic) {}
		dirs.push(lime.system.System.applicationStorageDirectory);
		#else
		dirs.push(Sys.getCwd());
		#end

		for (dir in dirs)
		{
			try
			{
				if (!FileSystem.exists(dir)) FileSystem.createDirectory(dir);
				var p:String = dir + "log.txt";
				File.saveContent(p, "=== Funkin.avi log " + Date.now().toString() + " ===\n");
				path = p;
				break;
			}
			catch (e:Dynamic) {}
		}
		if (path == null) return;

		var oldTrace = haxe.Log.trace;
		haxe.Log.trace = function(v:Dynamic, ?infos:haxe.PosInfos):Void
		{
			write(haxe.Log.formatOutput(v, infos));
			oldTrace(v, infos);
		};

		write("log path: " + path);
		write("cwd: " + Sys.getCwd());
		write("assets folder exists: " + FileSystem.exists(Sys.getCwd() + "assets"));
		write("mods folder exists: " + FileSystem.exists(Sys.getCwd() + "mods"));
		#if COPYSTATE_ALLOWED
		write("COPYSTATE_ALLOWED: ya");
		#else
		write("COPYSTATE_ALLOWED: TIDAK");
		#end
		#end
	}

	public static function write(s:String):Void
	{
		#if sys
		if (path == null) return;
		try
		{
			var f = File.append(path, false);
			f.writeString(s + "\n");
			f.close();
		}
		catch (e:Dynamic) {}
		#end
	}

	public static function onUncaught(e:openfl.events.UncaughtErrorEvent):Void
	{
		write("UNCAUGHT ERROR: " + Std.string(e.error));
		for (item in haxe.CallStack.exceptionStack(true))
			write("  " + Std.string(item));
	}
}
