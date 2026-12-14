
document.addEventListener("DOMContentLoaded", function () {

    console.log("OUR LOVE STORY WEBSITE LOADED!");

    const envelope = document.getElementById("envelope");
    const openLetterBtn = document.getElementById("openLetterBtn");

    const musicBtn = document.getElementById("musicBtn");
    const backgroundMusic = document.getElementById("backgroundMusic");


    // =====================================
    // ENVELOPE FUNCTION
    // =====================================

    function toggleLetter() {

        if (!envelope) return;

        envelope.classList.toggle("open");

        if (openLetterBtn) {

            openLetterBtn.textContent =
                envelope.classList.contains("open")
                    ? "Close your letter ♡"
                    : "I have something to tell you... ♡";

        }

    }

    if (envelope) {

        envelope.addEventListener("click", toggleLetter);

    }

    if (openLetterBtn) {

        openLetterBtn.addEventListener("click", toggleLetter);

    }


    // =====================================
    // BACKGROUND MUSIC FUNCTION
    // =====================================

    if (musicBtn && backgroundMusic) {

        backgroundMusic.loop = true;
        backgroundMusic.volume = 0.7;

        musicBtn.textContent = "♫ Play our song";

        // PLAY / PAUSE BUTTON
        musicBtn.addEventListener("click", async function (event) {

            event.preventDefault();
            event.stopPropagation();

            console.log("MUSIC BUTTON CLICKED!");

            if (backgroundMusic.paused) {

                try {

                    await backgroundMusic.play();

                    musicBtn.textContent = "♫ Pause our song";

                    musicBtn.classList.add("playing");

                    console.log("OUR SONG IS NOW PLAYING!");

                } catch (error) {

                    console.error("MUSIC ERROR:", error);

                    alert(
                        "Unable to play the song. Please check the audio file."
                    );

                }

            } else {

                backgroundMusic.pause();

                musicBtn.textContent = "♫ Play our song";

                musicBtn.classList.remove("playing");

                console.log("OUR SONG IS PAUSED!");

            }

        });


        // WHEN MUSIC STARTS
        backgroundMusic.addEventListener("play", function () {

            musicBtn.textContent = "♫ Pause our song";

            musicBtn.classList.add("playing");

        });


        // WHEN MUSIC PAUSES
        backgroundMusic.addEventListener("pause", function () {

            musicBtn.textContent = "♫ Play our song";

            musicBtn.classList.remove("playing");

        });


        // WHEN MUSIC ENDS
        backgroundMusic.addEventListener("ended", function () {

            musicBtn.textContent = "♫ Play our song";

        });


        // MUSIC ERROR
        backgroundMusic.addEventListener("error", function () {

            console.error("FAILED TO LOAD OURSONG.MP3");

        });

    } else {

        console.error("MUSIC BUTTON OR AUDIO ELEMENT NOT FOUND!");

    }


    console.log("ALL WEBSITE FUNCTIONS READY!");

});
