const { Room, RoomEvent, Track } = LivekitClient;

const status = document.getElementById("status");
const callButton = document.getElementById("call");
const hangupButton = document.getElementById("hangup");
let room = null;

callButton.onclick = async () => {
  callButton.disabled = true;
  status.textContent = "Connecting...";
  try {
    const response = await fetch("/api/token");
    const { serverUrl, token } = await response.json();

    room = new Room();
    room.on(RoomEvent.TrackSubscribed, (track) => {
      if (track.kind === Track.Kind.Audio) document.body.appendChild(track.attach());
    });
    room.on(RoomEvent.Disconnected, () => {
      status.textContent = "Call ended.";
      callButton.disabled = false;
      hangupButton.disabled = true;
    });

    await room.connect(serverUrl, token);
    await room.localParticipant.setMicrophoneEnabled(true);
    status.textContent = "Connected. Say hello to Timi!";
    hangupButton.disabled = false;
  } catch (error) {
    status.textContent = "Could not connect. Please try again.";
    callButton.disabled = false;
    console.error(error);
  }
};

hangupButton.onclick = async () => {
  if (room) await room.disconnect();
};
