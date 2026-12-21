// Extracts room dimensions, door object positions, and save point coordinates
// from UNDERTALE's data.win (numeric geometry only; no sprites, tiles, or code).
// Usage: UndertaleModCli load <data.win> -s tools/extract_rooms.csx
//        env UT_ROOMS_OUT = output json path
using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Text.Json.Nodes;

EnsureDataLoaded();

string outPath = Environment.GetEnvironmentVariable("UT_ROOMS_OUT");
if (string.IsNullOrEmpty(outPath))
    throw new Exception("UT_ROOMS_OUT environment variable is required.");

string N(UndertaleNamedResource r) => r?.Name?.Content ?? "";

var rooms = new JsonObject();
foreach (var r in Data.Rooms)
{
    string name = N(r);
    if (string.IsNullOrEmpty(name)) continue;

    var doors = new JsonArray();
    var savepoints = new JsonArray();

    foreach (var obj in r.GameObjects)
    {
        string oname = N(obj.ObjectDefinition);
        if (string.IsNullOrEmpty(oname)) continue;

        if (oname.StartsWith("obj_door", StringComparison.OrdinalIgnoreCase)
            || oname.StartsWith("obj_elevatordoor", StringComparison.OrdinalIgnoreCase)
            || oname.Equals("obj_markerA", StringComparison.OrdinalIgnoreCase)
            || oname.Equals("obj_markerB", StringComparison.OrdinalIgnoreCase)
            || oname.Equals("obj_markerC", StringComparison.OrdinalIgnoreCase)
            || oname.Equals("obj_markerD", StringComparison.OrdinalIgnoreCase))
        {
            doors.Add(new JsonObject
            {
                ["obj"] = oname,
                ["x"] = obj.X,
                ["y"] = obj.Y,
            });
        }
        else if (oname.IndexOf("savepoint", StringComparison.OrdinalIgnoreCase) >= 0)
        {
            savepoints.Add(new JsonObject
            {
                ["x"] = obj.X,
                ["y"] = obj.Y,
            });
        }
    }

    rooms[name] = new JsonObject
    {
        ["width"] = r.Width,
        ["height"] = r.Height,
        ["doors"] = doors,
        ["savepoints"] = savepoints,
    };
}

Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(outPath)));
File.WriteAllText(outPath, rooms.ToJsonString(new JsonSerializerOptions { WriteIndented = false }));
Console.WriteLine($"Extracted geometry for {rooms.Count} rooms to {outPath}");
