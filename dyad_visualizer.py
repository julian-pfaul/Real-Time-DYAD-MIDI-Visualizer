import pygame
import pygame.midi

import sys

pygame.midi.init()

device_infos = [(device_id, pygame.midi.get_device_info(device_id)) for device_id in range(pygame.midi.get_count())]
assert len(device_infos) >= 1, "No Accessable MIDI Devices!"

input_device_infos = list(filter(lambda x: x[1][2] == 1, device_infos))
output_device_infos = list(filter(lambda x: x[1][3] == 1, device_infos))


def load_input_device(device_id=pygame.midi.get_default_input_id()):
    device_info = pygame.midi.get_device_info(device_id)
    device = pygame.midi.Input(device_id)

    return device, device_id, device_info


device, device_id, device_info = load_input_device()

pygame.display.init()

display_modes = pygame.display.list_modes()
maximum_mode = max(display_modes, key=lambda x: x[0]*x[1])

pygame.display.set_mode(maximum_mode, flags=pygame.RESIZABLE)

pygame.font.init()
default_font_name = pygame.font.get_default_font()
font = pygame.font.Font(default_font_name)

done = False

#https://gist.github.com/Eckankar/3a730a072107f4c882b56d445b465eed
def rainbow_color(value):
    step = (value // 256) % 6
    pos = value % 256

    if step == 0:
        return (255, pos, 0)
    if step == 1:
        return (255-pos, 255, 0)
    if step == 2:
        return (0, 255, pos)
    if step == 3:
        return (0, 255-pos, 255)
    if step == 4:
        return (pos, 0, 255)
    if step == 5:
        return (255, 0, 255-pos)


TONE_CLASSES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
TONE_CLASSES_AMOUNT = len(TONE_CLASSES)

FULL_ROTATION_DEGREES = 360

RADIUS_SCALE = 0.8
NODE_RADIUS_FACTOR = 1.0 / 24.0
LINE_RADIUS_FACTOR = 1.0 / 12.0

FONT_SIZE_FACTOR = 1.0 / 64.0

BACKGROUND_COLOR = pygame.Color(0, 0, 0)
DISPLAY_RECT_COLOR = pygame.Color(70, 70, 70)
NODE_COLOR = pygame.Color(255, 255, 255)
ACTIVE_NODE_COLOR = pygame.Color(196, 70, 70)
TEXT_COLOR = pygame.Color(0, 0, 0)

CONNECTION_CATEGORY_COLORS = []

for index, tone in enumerate(TONE_CLASSES):
    CONNECTION_CATEGORY_COLORS.append(pygame.Color(rainbow_color(255*6 / TONE_CLASSES_AMOUNT * index)))

TONE_CLASS_TO_COF_CLASS_MAP = {}

for index, tone in enumerate(TONE_CLASSES):
    distance = index * 7 # 7 semitones in a fifth
    tone_class = distance % 12

    TONE_CLASS_TO_COF_CLASS_MAP[index] = tone_class

print(TONE_CLASS_TO_COF_CLASS_MAP)

def draw_vector(surface, source, off_set):
    pygame.draw.circle(surface, pygame.Color(255, 255, 255), source, 5)
    pygame.draw.line(surface, pygame.Color(255, 255, 255), source, source+off_set)
    pygame.draw.circle(surface, pygame.Color(255, 255, 255), source+off_set, 5)


def draw_node(surface, position, radius, active=False):
    pygame.draw.circle(surface, NODE_COLOR if not active else ACTIVE_NODE_COLOR, position, radius)

def draw_text(surface, font, position, text, text_color=TEXT_COLOR, draw_corner=False):
    text_surface = font.render(text, 0, text_color)
    ts_width, ts_height = text_surface.get_size()

    if draw_corner:
        ts_width, ts_height = 0, 0

    surface.blit(text_surface, (position[0] - ts_width / 2, position[1] - ts_height / 2))

def draw_connection(surface, source_node_position, destination_node_position, line_radius, connection_category):
    color = CONNECTION_CATEGORY_COLORS[connection_category]

    pygame.draw.line(surface, color, source_node_position, destination_node_position, line_radius)


COF_STRUCTURE = True

active_pitches = []

while not done:
    while True:
        event = pygame.event.poll()

        if event.type == pygame.NOEVENT:
            break
        elif event.type == pygame.VIDEORESIZE:
            width, height = event.size
            minimal_dimension = min(width, height)

            font_size = int(minimal_dimension * FONT_SIZE_FACTOR)
            font = pygame.font.Font(default_font_name, font_size)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F1:
                cur_device_id = device_id

                in_index = None
                for index, info in enumerate(input_device_infos):
                    if info[0] == cur_device_id:
                        in_index = index
                        break

                next_dev_info = input_device_infos[in_index+1 if in_index+1 < len(input_device_infos) else 0]
                next_id = next_dev_info[0]

                updated_info = pygame.midi.get_device_info(next_id)
                is_open = updated_info[4]

                device.close()

                if is_open == 1:
                    pygame.midi.quit()
                    pygame.midi.init()

                active_pitches.clear()

                device, device_id, device_info = load_input_device(next_id)
            elif event.key == pygame.K_F2:
                COF_STRUCTURE = not COF_STRUCTURE

        elif event.type == pygame.QUIT:
            done = True

    while device.poll():
        event_list = device.read(1)

        event, timing = event_list[0]
        event_type = event[0]
        pitch = event[1]

        if event_type == 144:
            active_pitches.append(pitch)
        elif event_type == 128 and pitch in active_pitches:
            active_pitches.remove(pitch)

        print(active_pitches)

    surface = pygame.display.get_surface()
    surface.fill(BACKGROUND_COLOR)

    width, height = surface.get_size()
    minimal_dimension = min(width, height)

    display_rect = pygame.Rect(
        (width - minimal_dimension) / 2,
        (height - minimal_dimension) / 2,
        minimal_dimension,
        minimal_dimension
    )

    pygame.draw.rect(surface, DISPLAY_RECT_COLOR, display_rect)

    middle_point = pygame.Vector2(display_rect.x + display_rect.width / 2, display_rect.y + display_rect.height / 2)
    maximum_radius = display_rect.width / 2

    nodes = []
    for tone_class_index in range(TONE_CLASSES_AMOUNT):
        tone_vector = pygame.Vector2(maximum_radius * RADIUS_SCALE, 0).rotate(FULL_ROTATION_DEGREES / TONE_CLASSES_AMOUNT * tone_class_index - 90)

        index = tone_class_index
        if COF_STRUCTURE:
            index = TONE_CLASS_TO_COF_CLASS_MAP[index]

        active = False

        for pitch in active_pitches:
            tone_class = pitch % 12
            if index == tone_class:
                active = True

        nodes.append((TONE_CLASSES[index], middle_point + tone_vector, active))



    connections = []

    for index, active_pitch in enumerate(active_pitches):
        tone_class = active_pitch  % TONE_CLASSES_AMOUNT

        for other_index, other_pitch in enumerate(active_pitches):
            if other_index != index:
                other_class = other_pitch % TONE_CLASSES_AMOUNT

                if tone_class == other_class:
                    continue

                #interval
                connection_category = abs(active_pitch - other_pitch) % TONE_CLASSES_AMOUNT

                douplicate = False
                for connection in connections:
                    if (connection[0] == tone_class and connection[1] == other_class) or (connection[0] == other_class and connection[1] == tone_class):
                        douplicate = True

                if not douplicate:
                    connections.append((tone_class, other_class, connection_category))

    for connection in connections:
        source_node_index = connection[0]

        if COF_STRUCTURE:
            source_node_index = TONE_CLASS_TO_COF_CLASS_MAP[source_node_index]

        destination_node_index = connection[1]

        if COF_STRUCTURE:
            destination_node_index = TONE_CLASS_TO_COF_CLASS_MAP[destination_node_index]

        source_node = nodes[source_node_index]
        destination_node = nodes[destination_node_index]

        connection_category = connection[2]

        line_radius = int(minimal_dimension * LINE_RADIUS_FACTOR)

        draw_connection(surface, source_node[1], destination_node[1], line_radius, connection_category)

    for node in nodes:
        node_radius = minimal_dimension * NODE_RADIUS_FACTOR

        draw_node(surface, node[1], node_radius, node[2])
        draw_text(surface, font, node[1], node[0])

    device_name_text = device_info[1].decode('utf-8')

    draw_text(surface, font, (0, 0), "PRESS F1 TO CYCLE THROUGH MIDI INPUT DEVICES: "+ device_name_text, text_color=pygame.Color(255, 255, 255), draw_corner=True)
    draw_text(surface, font, (0, font_size), "PRESS F2 TO SWITCH BETWEEN DISPLAY MODES", text_color=pygame.Color(255, 255, 255), draw_corner=True)

    #draw_text(surface, font, (0, 20), str(active_pitches), text_color=pygame.Color(255, 255, 255), draw_corner=True)
    #draw_text(surface, font, (0, 40), str(connections), text_color=pygame.Color(255, 255, 255), draw_corner=True)

    pygame.display.flip()

pygame.quit()
