import asyncio
import json
import math
import os
import random
import time
import uuid
from dataclasses import dataclass
from datetime import datetime

import websockets


HOST = os.environ.get("HOST", "localhost")
PORT = int(os.environ.get("PORT", "8765"))

MIN_ALTITUDE = 1.0
MAX_ALTITUDE = 30.0
MAX_NAME_LENGTH = 16

SPAWN_POSITION = (0.0, 5.0, 0.0)
MAX_HEALTH = 100
MAX_ENERGY = 100.0
RESPAWN_DELAY = 3.0
ENERGY_COST_PER_UNIT = 0.08
ENERGY_RECHARGE_PER_SECOND = 30.0

SHOT_RANGE = 80.0
HIT_RADIUS = 1.5
BASE_SHOT_DAMAGE = 25
WORLD_MESSAGES_PER_SECOND = 10

STATION_POSITION = (20.0, 3.0, 20.0)
STATION_SIZE = 6.0

BASE_SPEED_MULTIPLIER = 1.0
SPEED_BONUS_PER_ORB = 0.15
MAX_SPEED_MULTIPLIER = 1.75
DAMAGE_BONUS_PER_ORB = 5
MAX_SHOT_DAMAGE = 60

ORB_COUNT = 20
ORB_RADIUS = 1.6
ORB_RESPAWN_DELAY = 4.0
ORB_SCORE_VALUE = 1
HEALTH_ORB_HEAL = 35
ENERGY_ORB_GAIN = 40.0
ORB_BONUS_TYPES = ("health", "energy", "speed", "damage")
ORB_MIN_X = -45.0
ORB_MAX_X = 45.0
ORB_MIN_Z = -45.0
ORB_MAX_Z = 45.0
ORB_MIN_Y = 3.0
ORB_MAX_Y = 18.0
MIN_ORB_DISTANCE_FROM_SPAWN = 14.0
MIN_ORB_DISTANCE_FROM_STATION = 12.0
MIN_DISTANCE_BETWEEN_ORBS = 10.0


@dataclass
class Player:
    id: str
    name: str
    websocket: object
    ship_id: str = "spaceship"
    x: float = SPAWN_POSITION[0]
    y: float = SPAWN_POSITION[1]
    z: float = SPAWN_POSITION[2]
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    health: int = MAX_HEALTH
    energy: float = MAX_ENERGY
    score: int = 0
    is_alive: bool = True
    respawn_end_time: float = 0.0
    speed_multiplier: float = BASE_SPEED_MULTIPLIER
    shot_damage: int = BASE_SHOT_DAMAGE


@dataclass
class Orb:
    id: str
    bonus_type: str
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    is_active: bool = True
    respawn_time: float = 0.0


players = {}
orbs = []


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def clean_name(name):
    if not isinstance(name, str):
        return "Player"

    name = name.strip()

    if name == "":
        return "Player"

    return name[:MAX_NAME_LENGTH]


def clean_ship_id(ship_id):
    if not isinstance(ship_id, str):
        return "spaceship"

    characters = []

    for character in ship_id.strip().lower():
        if character.isalnum():
            characters.append(character)

    cleaned_value = "".join(characters)
    return cleaned_value if cleaned_value != "" else "spaceship"


def number_from_message(message, key, default=0.0):
    try:
        return float(message.get(key, default))
    except (TypeError, ValueError):
        return default


def make_station_message():
    return {
        "x": STATION_POSITION[0],
        "y": STATION_POSITION[1],
        "z": STATION_POSITION[2],
        "size": STATION_SIZE,
    }


def make_orb_message(orb):
    return {
        "id": orb.id,
        "bonusType": orb.bonus_type,
        "x": orb.x,
        "y": orb.y,
        "z": orb.z,
    }


def make_world_message(now=None):
    if len(orbs) == 0:
        create_orbs()

    if now is None:
        now = time.monotonic()

    player_list = []

    for player in list(players.values()):
        respawn_seconds = 0.0

        if not player.is_alive:
            respawn_seconds = max(0.0, player.respawn_end_time - now)

        player_list.append(
            {
                "id": player.id,
                "name": player.name,
                "shipId": player.ship_id,
                "x": player.x,
                "y": player.y,
                "z": player.z,
                "yaw": player.yaw,
                "pitch": player.pitch,
                "roll": player.roll,
                "health": player.health,
                "energy": player.energy,
                "score": player.score,
                "isAlive": player.is_alive,
                "respawnSeconds": respawn_seconds,
                "speedMultiplier": player.speed_multiplier,
                "shotDamage": player.shot_damage,
            }
        )

    orb_list = [make_orb_message(orb) for orb in orbs if orb.is_active]
    return {"type": "world", "players": player_list, "station": make_station_message(), "orbs": orb_list}


def pick_random_orb_bonus():
    return random.choice(ORB_BONUS_TYPES)


def is_far_enough_from_other_orbs(candidate_position, orb_to_ignore=None):
    for orb in orbs:
        if orb is orb_to_ignore or not orb.is_active:
            continue

        orb_position = (orb.x, orb.y, orb.z)

        if distance(candidate_position, orb_position) < MIN_DISTANCE_BETWEEN_ORBS:
            return False

    return True


def pick_random_orb_position(orb_to_ignore=None):
    fallback_position = (0.0, ORB_MIN_Y, 0.0)

    for _ in range(30):
        candidate_position = (
            random.uniform(ORB_MIN_X, ORB_MAX_X),
            random.uniform(ORB_MIN_Y, ORB_MAX_Y),
            random.uniform(ORB_MIN_Z, ORB_MAX_Z),
        )

        fallback_position = candidate_position

        if distance(candidate_position, SPAWN_POSITION) < MIN_ORB_DISTANCE_FROM_SPAWN:
            continue

        if distance(candidate_position, STATION_POSITION) < MIN_ORB_DISTANCE_FROM_STATION:
            continue

        if not is_far_enough_from_other_orbs(candidate_position, orb_to_ignore):
            continue

        return candidate_position

    return fallback_position


def respawn_orb(orb):
    orb.bonus_type = pick_random_orb_bonus()
    orb.x, orb.y, orb.z = pick_random_orb_position(orb)
    orb.is_active = True
    orb.respawn_time = 0.0


def create_orbs():
    if len(orbs) > 0:
        return

    for orb_index in range(ORB_COUNT):
        orb = Orb(id=f"orb_{orb_index + 1}", bonus_type=pick_random_orb_bonus())
        respawn_orb(orb)
        orbs.append(orb)


def reset_player_at_spawn(player):
    player.x = SPAWN_POSITION[0]
    player.y = SPAWN_POSITION[1]
    player.z = SPAWN_POSITION[2]
    player.yaw = 0.0
    player.pitch = 0.0
    player.roll = 0.0


def kill_player(player, reason, now=None):
    if player is None or not player.is_alive:
        return

    if now is None:
        now = time.monotonic()

    if reason == "energy":
        player.energy = 0.0
    else:
        player.health = 0

    player.is_alive = False
    player.respawn_end_time = now + RESPAWN_DELAY


def try_respawn_player(player, now):
    if player.is_alive or now < player.respawn_end_time:
        return False

    reset_player_at_spawn(player)
    player.health = MAX_HEALTH
    player.energy = MAX_ENERGY
    player.is_alive = True
    player.respawn_end_time = 0.0
    return True


def drain_energy_from_movement(player, old_position, new_position):
    if player is None or not player.is_alive:
        return

    move_distance = distance(old_position, new_position)

    if move_distance <= 0.0001:
        return

    player.energy = max(0.0, player.energy - move_distance * ENERGY_COST_PER_UNIT)

    if player.energy <= 0.0:
        kill_player(player, "energy")


def is_player_inside_station(player):
    half_size = STATION_SIZE * 0.5

    return (
        abs(player.x - STATION_POSITION[0]) <= half_size
        and abs(player.y - STATION_POSITION[1]) <= half_size
        and abs(player.z - STATION_POSITION[2]) <= half_size
    )


def recharge_player(player, delta_time):
    if player is None or not player.is_alive:
        return

    player.energy = min(MAX_ENERGY, player.energy + ENERGY_RECHARGE_PER_SECOND * delta_time)


def update_orbs(now):
    for orb in orbs:
        if not orb.is_active and now >= orb.respawn_time:
            respawn_orb(orb)


def update_players(delta_time, now):
    for player in list(players.values()):
        if player.is_alive:
            if is_player_inside_station(player):
                recharge_player(player, delta_time)
        else:
            try_respawn_player(player, now)

    update_orbs(now)


def collect_orb(player, orb, now=None):
    if player is None or orb is None or not orb.is_active:
        return

    if now is None:
        now = time.monotonic()

    player.score += ORB_SCORE_VALUE

    if orb.bonus_type == "health":
        player.health = min(MAX_HEALTH, player.health + HEALTH_ORB_HEAL)
    elif orb.bonus_type == "energy":
        player.energy = min(MAX_ENERGY, player.energy + ENERGY_ORB_GAIN)
    elif orb.bonus_type == "speed":
        player.speed_multiplier = min(MAX_SPEED_MULTIPLIER, player.speed_multiplier + SPEED_BONUS_PER_ORB)
    elif orb.bonus_type == "damage":
        player.shot_damage = min(MAX_SHOT_DAMAGE, player.shot_damage + DAMAGE_BONUS_PER_ORB)

    orb.is_active = False
    orb.respawn_time = now + ORB_RESPAWN_DELAY


async def send_json(websocket, message):
    await websocket.send(json.dumps(message))


async def broadcast(message):
    if len(players) == 0:
        return

    text = json.dumps(message)
    websockets_to_remove = []

    for player in list(players.values()):
        try:
            await player.websocket.send(text)
        except websockets.exceptions.ConnectionClosed:
            websockets_to_remove.append(player.websocket)

    for websocket in websockets_to_remove:
        await remove_player(websocket)


async def broadcast_world_loop():
    delay = 1.0 / WORLD_MESSAGES_PER_SECOND
    last_time = time.monotonic()

    while True:
        await asyncio.sleep(delay)

        if len(players) == 0:
            last_time = time.monotonic()
            continue

        now = time.monotonic()
        delta_time = now - last_time
        last_time = now

        update_players(delta_time, now)
        await broadcast(make_world_message(now))


async def handle_client(websocket):
    print(f"{datetime.now():%I:%M:%S %p} Client connected")

    try:
        async for raw_message in websocket:
            await handle_message(websocket, raw_message)
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        await remove_player(websocket)


async def handle_message(websocket, raw_message):
    try:
        message = json.loads(raw_message)
    except json.JSONDecodeError:
        print(f"{datetime.now():%I:%M:%S %p} Invalid JSON ignored:", raw_message)
        return

    message_type = message.get("type")

    if message_type == "join":
        await handle_join(websocket, message)
    elif message_type == "state":
        handle_state(websocket, message)
    elif message_type == "shoot":
        await handle_shoot(websocket, message)


async def handle_join(websocket, message):
    if websocket in players:
        players[websocket].name = clean_name(message.get("name"))
        players[websocket].ship_id = clean_ship_id(message.get("shipId"))
        return

    player = Player(
        id="player_" + uuid.uuid4().hex[:8],
        name=clean_name(message.get("name")),
        websocket=websocket,
        ship_id=clean_ship_id(message.get("shipId")),
    )

    reset_player_at_spawn(player)
    players[websocket] = player

    await send_json(websocket, {"type": "welcome", "id": player.id})
    await broadcast(make_world_message())

    print(player.name, f"{datetime.now():%I:%M:%S %p} joined as", player.id)


def handle_state(websocket, message):
    player = players.get(websocket)

    if player is None or not player.is_alive:
        return

    old_position = (player.x, player.y, player.z)

    player.x = number_from_message(message, "x")
    player.y = clamp(number_from_message(message, "y", SPAWN_POSITION[1]), MIN_ALTITUDE, MAX_ALTITUDE)
    player.z = number_from_message(message, "z")
    player.yaw = number_from_message(message, "yaw")
    player.pitch = number_from_message(message, "pitch")
    player.roll = number_from_message(message, "roll")

    new_position = (player.x, player.y, player.z)
    drain_energy_from_movement(player, old_position, new_position)


async def handle_shoot(websocket, message):
    shooter = players.get(websocket)

    if shooter is None or not shooter.is_alive:
        return

    shot_position = (
        number_from_message(message, "x", shooter.x),
        clamp(number_from_message(message, "y", shooter.y), MIN_ALTITUDE, MAX_ALTITUDE),
        number_from_message(message, "z", shooter.z),
    )

    shot_direction = normalize(
        (
            number_from_message(message, "dx", 0.0),
            number_from_message(message, "dy", 0.0),
            number_from_message(message, "dz", 1.0),
        )
    )

    await broadcast(
        {
            "type": "shoot_event",
            "id": shooter.id,
            "x": shot_position[0],
            "y": shot_position[1],
            "z": shot_position[2],
            "dx": shot_direction[0],
            "dy": shot_direction[1],
            "dz": shot_direction[2],
        }
    )

    target_player, player_hit_distance = find_hit_player(shooter, shot_position, shot_direction)
    target_orb, orb_hit_distance = find_hit_orb(shot_position, shot_direction)

    if target_player is not None and (target_orb is None or player_hit_distance <= orb_hit_distance):
        target_player.health = max(0, target_player.health - shooter.shot_damage)

        if target_player.health == 0:
            shooter.score += 1
            kill_player(target_player, "health")

        await broadcast({"type": "hit", "targetId": target_player.id, "health": target_player.health})
        await broadcast(make_world_message())
        return

    if target_orb is not None:
        collect_orb(shooter, target_orb)


def normalize(vector):
    x, y, z = vector
    length = math.sqrt(x * x + y * y + z * z)

    if length <= 0.0001:
        return (0.0, 0.0, 1.0)

    return (x / length, y / length, z / length)


def find_hit_player(shooter, shot_position, shot_direction):
    closest_target = None
    closest_distance_along_ray = SHOT_RANGE

    for target in players.values():
        if target.id == shooter.id or not target.is_alive:
            continue

        distance_to_ray, distance_along_ray = ray_distance_to_point(
            shot_position,
            shot_direction,
            (target.x, target.y, target.z),
        )

        if distance_to_ray <= HIT_RADIUS and 0.0 <= distance_along_ray <= closest_distance_along_ray:
            closest_target = target
            closest_distance_along_ray = distance_along_ray

    return closest_target, closest_distance_along_ray


def find_hit_orb(shot_position, shot_direction):
    closest_orb = None
    closest_distance_along_ray = SHOT_RANGE

    for orb in orbs:
        if not orb.is_active:
            continue

        distance_to_ray, distance_along_ray = ray_distance_to_point(
            shot_position,
            shot_direction,
            (orb.x, orb.y, orb.z),
        )

        if distance_to_ray <= ORB_RADIUS and 0.0 <= distance_along_ray <= closest_distance_along_ray:
            closest_orb = orb
            closest_distance_along_ray = distance_along_ray

    return closest_orb, closest_distance_along_ray


def ray_distance_to_point(ray_start, ray_direction, point_position):
    to_player = (
        point_position[0] - ray_start[0],
        point_position[1] - ray_start[1],
        point_position[2] - ray_start[2],
    )

    distance_along_ray = dot(to_player, ray_direction)

    closest_point = (
        ray_start[0] + ray_direction[0] * distance_along_ray,
        ray_start[1] + ray_direction[1] * distance_along_ray,
        ray_start[2] + ray_direction[2] * distance_along_ray,
    )

    distance_to_ray = distance(point_position, closest_point)
    return distance_to_ray, distance_along_ray


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def distance(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    dz = a[2] - b[2]
    return math.sqrt(dx * dx + dy * dy + dz * dz)


async def remove_player(websocket):
    player = players.pop(websocket, None)

    if player is None:
        return

    print(player.name, f"{datetime.now():%I:%M:%S %p} disconnected")
    await broadcast({"type": "disconnect", "id": player.id})
    await broadcast(make_world_message())


async def main():
    create_orbs()
    print(f"Starting server on ws://{HOST}:{PORT}")

    asyncio.create_task(broadcast_world_loop())

    async with websockets.serve(handle_client, HOST, PORT):
        print(f"{datetime.now():%I:%M:%S %p} Server ready. Press Ctrl+C to stop.")
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{datetime.now():%I:%M:%S %p} Server stopped")
