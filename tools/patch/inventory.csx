// Writes a text inventory of a GameMaker data file: every asset except code
// bodies, one line per fact, so two data files can be compared with diff.
// Usage: UndertaleModCli load <data.win> -s inventory.csx   (env UT_INVENTORY_OUT = output file)
using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Security.Cryptography;
using System.Collections.Generic;
using ImageMagick;
using UndertaleModLib.Util;

EnsureDataLoaded();

string outPath = Environment.GetEnvironmentVariable("UT_INVENTORY_OUT");
var lines = new List<string>();
var worker = new TextureWorker();

string N(UndertaleNamedResource r) => r?.Name?.Content ?? "-";
string S(UndertaleString s) => s?.Content ?? "-";
string Hash(byte[] b) => Convert.ToHexString(SHA256.HashData(b)).Substring(0, 16);
string Tex(UndertaleTexturePageItem t)
{
    if (t is null) return "-";
    using IMagickImage<byte> img = worker.GetTextureFor(t, "x", false);
    return $"{t.BoundingWidth}x{t.BoundingHeight}:{Hash(img.GetPixels().ToByteArray(PixelMapping.RGBA))}";
}

var g = Data.GeneralInfo;
lines.Add($"general name={S(g.Name)} display={S(g.DisplayName)} file={S(g.FileName)} config={S(g.Config)} steam={g.SteamAppID} info={g.Info} window={g.DefaultWindowWidth}x{g.DefaultWindowHeight}");
lines.Add("roomorder " + string.Join(",", g.RoomOrder.Select(r => N(r.Resource))));
foreach (var s in Data.GlobalInitScripts) lines.Add($"globalinit {N(s.Code)}");
foreach (var s in Data.Scripts) lines.Add($"script {N(s)} code={N(s.Code)}");
foreach (var s in Data.Sounds) lines.Add($"sound {N(s)} file={S(s.File)} type={S(s.Type)} flags={s.Flags} vol={s.Volume} group={N(s.AudioGroup)} audio={(s.AudioFile is null ? "-" : Hash(s.AudioFile.Data))}");
foreach (var s in Data.Sprites)
{
    lines.Add($"sprite {N(s)} size={s.Width}x{s.Height} origin={s.OriginX},{s.OriginY} bbox={s.MarginLeft},{s.MarginRight},{s.MarginBottom},{s.MarginTop} mode={s.BBoxMode} sep={s.SepMasks} frames={s.Textures.Count} masks={s.CollisionMasks.Count}");
    for (int i = 0; i < s.Textures.Count; i++) lines.Add($"sprite {N(s)} frame{i} {Tex(s.Textures[i]?.Texture)}");
    for (int i = 0; i < s.CollisionMasks.Count; i++) lines.Add($"sprite {N(s)} mask{i} {Hash(s.CollisionMasks[i].Data)}");
}
foreach (var b in Data.Backgrounds) lines.Add($"background {N(b)} {Tex(b.Texture)} transparent={b.Transparent} smooth={b.Smooth}");
foreach (var f in Data.Fonts) lines.Add($"font {N(f)} display={S(f.DisplayName)} size={f.EmSize} glyphs={f.Glyphs.Count} {Tex(f.Texture)}");
foreach (var p in Data.Paths) lines.Add($"path {N(p)} smooth={p.IsSmooth} closed={p.IsClosed} points={string.Join(";", p.Points.Select(q => $"{q.X},{q.Y},{q.Speed}"))}");
foreach (var o in Data.GameObjects)
{
    lines.Add($"object {N(o)} sprite={N(o.Sprite)} mask={N(o.TextureMaskId)} parent={N(o.ParentId)} visible={o.Visible} solid={o.Solid} persistent={o.Persistent} depth={o.Depth}");
    for (int t = 0; t < o.Events.Count; t++)
        foreach (var e in o.Events[t])
            lines.Add($"object {N(o)} event {t}:{e.EventSubtype} " + string.Join(",", e.Actions.Select(a => N(a.CodeId))));
}
foreach (var r in Data.Rooms)
{
    lines.Add($"room {N(r)} caption={S(r.Caption)} size={r.Width}x{r.Height} speed={r.Speed} persistent={r.Persistent} color={r.BackgroundColor} creation={N(r.CreationCodeId)} flags={r.Flags}");
    for (int i = 0; i < r.Backgrounds.Count; i++) { var b = r.Backgrounds[i]; if (b.Enabled || b.BackgroundDefinition != null) lines.Add($"room {N(r)} bg{i} {N(b.BackgroundDefinition)} fg={b.Foreground} pos={b.X},{b.Y} tile={b.TiledHorizontally},{b.TiledVertically} speed={b.SpeedX},{b.SpeedY} stretch={b.Stretch} enabled={b.Enabled}"); }
    for (int i = 0; i < r.Views.Count; i++) { var v = r.Views[i]; if (v.Enabled) lines.Add($"room {N(r)} view{i} {v.ViewX},{v.ViewY},{v.ViewWidth},{v.ViewHeight} port={v.PortX},{v.PortY},{v.PortWidth},{v.PortHeight} border={v.BorderX},{v.BorderY} follow={N(v.ObjectId)}"); }
    foreach (var i in r.GameObjects) lines.Add($"room {N(r)} inst {i.InstanceID} {N(i.ObjectDefinition)} at={i.X},{i.Y} scale={i.ScaleX},{i.ScaleY} rot={i.Rotation} color={i.Color} code={N(i.CreationCode)}");
    var tileText = string.Join(";", r.Tiles.Select(t => $"{t.X},{t.Y},{N(t.BackgroundDefinition)},{t.SourceX},{t.SourceY},{t.Width},{t.Height},{t.TileDepth},{t.ScaleX},{t.ScaleY},{t.Color}"));
    lines.Add($"room {N(r)} tiles={r.Tiles.Count} hash={Hash(Encoding.UTF8.GetBytes(tileText))}");
}
foreach (var c in Data.Code) lines.Add($"code {N(c)} args={c.ArgumentsCount} locals={c.LocalsCount} parent={(c.ParentEntry is null ? "-" : N(c.ParentEntry))}");
File.WriteAllLines(outPath, lines);
