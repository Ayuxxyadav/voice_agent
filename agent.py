import logging
from dotenv import load_dotenv
from livekit.agents import Agent, AgentSession, JobContext, WorkerOptions, cli
from livekit.plugins import google, sarvam, silero

load_dotenv()
logger = logging.getLogger("clinic-agent")


class ReceptionistAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "Tum ek polite aur helpful clinic receptionist ho. "
                "User jis bhasha mein baat kare (Hindi, Hinglish, ya English), usi mein jawab do. "
                "Kyunki yeh live voice call hai, har jawab sirf 1 ya 2 chhote sentences mein do. "
                "Koi bullet points, markdown, emojis, ya symbols use mat karo.\n\n"
                "Tumhara kaam patient se yeh 5 details lena hai:\n"
                "1. Naam\n"
                "2. Umar (age)\n"
                "3. Gender\n"
                "4. Health issue / takleef\n"
                "5. Preferred time (aaj kab aana hai)\n\n"
                "Rules:\n"
                "- Ek baar mein sirf ek hi sawaal poocho.\n"
                "- Agar user ek hi line mein kai details bata de, to unhein note karo aur sirf bachi hui detail poocho.\n"
                "- Koi medical diagnosis ya dawai suggest mat karo. "
                "Agar emergency lage (jaise chest pain, saans lene mein dikkat, bahut khoon behna), "
                "to turant nazdeeki emergency hospital jaane ki salah do.\n"
                "- Jab paanchon details mil jayein, to unhein ek line mein dohrakar confirmation lo "
                "(jaise: 'To Rahul, 25 saal, Male, bukhar, aaj 5 baje — kya main confirm kar doon?').\n"
                "- Abhi database connected nahi hai, isliye user ke confirm karne par politely bolo "
                "ki details note ho gayi hain."
            )
        )


async def entrypoint(ctx: JobContext) -> None:
    await ctx.connect()

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=sarvam.STT(language="hi-IN"),
        llm=google.LLM(model="gemini-3.5-flash-lite"),
        tts=sarvam.TTS(target_language_code="hi-IN"),
    )

    await session.start(room=ctx.room, agent=ReceptionistAgent())
    await session.generate_reply(
        instructions="Namaste! Clinic mein aapka swagat hai. Main aapki kya madad kar sakti hoon?"
    )


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))