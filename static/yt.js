const playlist = window.PLAYLIST || [];
let trackIdx = 0, ytPlayer = null, ytReady = false, wantPlay = false;
const musicBtn = document.getElementById("musicBtn");
const musicTitle = document.getElementById("musicTitle");
const s = document.createElement("script");
s.src = "https://youtube.com";
document.head.appendChild(s);

window.onYouTubeIframeAPIReady = function() {
  if (!playlist.length || !playlist[0].video_id) return;
  ytPlayer = new YT.Player("ytPlayer", {
    height: "200", width: "200", videoId: playlist[0].video_id,
    playerVars: { autoplay: 0, controls: 0, playsinline: 1 },
    events: {
      onReady: e => { ytReady = true; e.target.setVolume(40); if (wantPlay) e.target.playVideo(); },
      onStateChange: e => {
        if (e.data === 1) musicBtn.textContent = "❚❚";
        if (e.data === 2) musicBtn.textContent = "▶";
        if (e.data === 0) loadTrack(trackIdx + 1, true);
      },
      onError: () => loadTrack(trackIdx + 1, true)
    }
  });
};

function loadTrack(idx, play = true) {
  trackIdx = (idx + playlist.length) % playlist.length;
  musicTitle.textContent = playlist[trackIdx].title;
  if (!ytReady) { wantPlay = play; return; }
  play ? (ytPlayer.loadVideoById(playlist[trackIdx].video_id), musicBtn.textContent = "❚❚")
       : (ytPlayer.cueVideoById(playlist[trackIdx].video_id), musicBtn.textContent = "▶");
}

window.toggleMusic = () => {
  if (!ytReady) { wantPlay = true; return; }
  ytPlayer.getPlayerState() === 1 ? (ytPlayer.pauseVideo(), musicBtn.textContent = "▶")
                                  : (ytPlayer.playVideo(), musicBtn.textContent = "❚❚");
};
window.nextTrack = () => loadTrack(trackIdx + 1, true);
window.prevTrack = () => loadTrack(trackIdx - 1, true);
