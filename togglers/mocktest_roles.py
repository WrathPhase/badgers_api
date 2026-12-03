import discord

ROLE_MAP: dict[str, int] = {
    "p_375496138381332481": 1577678978246910113,  # mocktest 1 (red1)
    "p_375496143607435272": 1577679030872707193,  # mocktest 2 (red2)
    "p_375496148288278537": 1577679101852909599,  # mocktest 3 (red3)
}


async def handle_interaction(interaction: discord.Interaction) -> bool:
    if interaction.type != discord.InteractionType.component:
        return False

    custom_id = (interaction.data or {}).get("custom_id", "")
    if custom_id not in ROLE_MAP:
        return False

    # Acknowledge immediately so Discord never times out
    await interaction.response.defer(ephemeral=True)

    if interaction.guild is None or not isinstance(interaction.user, discord.Member):
        await interaction.followup.send("This only works inside a server.", ephemeral=True)
        return True

    role = interaction.guild.get_role(ROLE_MAP[custom_id])
    if role is None:
        await interaction.followup.send("Role not found.", ephemeral=True)
        return True

    member = interaction.user
    has_role = any(r.id == role.id for r in member.roles)

    try:
        if has_role:
            await member.remove_roles(role, reason="Mocktest button toggle")
            await interaction.followup.send(f"Removed {role.name}.", ephemeral=True)
        else:
            await member.add_roles(role, reason="Mocktest button toggle")
            await interaction.followup.send(f"Added {role.name}.", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("Missing permission to manage that role.", ephemeral=True)
    except discord.HTTPException:
        await interaction.followup.send("Couldn't update that role right now.", ephemeral=True)

    return True
  
