import pygame
import math
import sys
import random

pygame.init()

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
SIDEBAR_WIDTH = 250
SIM_WIDTH = SCREEN_WIDTH - SIDEBAR_WIDTH
SIM_HEIGHT = SCREEN_HEIGHT


FPS = 60
clock = pygame.time.Clock()
FONT_SMALL = pygame.font.SysFont("firasans", 13)
FONT_MEDIUM = pygame.font.SysFont("firasans", 16, bold=True)
FONT_LARGE = pygame.font.SysFont("firasans", 25, bold=True)

WHITE = (230, 230, 230)
BLACK = (0, 0, 0)
DARK_GRAY = (15, 15, 25)
ACCENT_COLOR = (0, 255, 100)
BUTTON_COLOR = (50, 70, 100)

SUN_COLOR = (255, 190, 0)
MERCURY_COLOR = (120, 120, 120)
VENUS_COLOR = (240, 230, 180)
EARTH_COLOR = (20, 120, 200)
MARS_COLOR = (200, 80, 50)
JUPITER_COLOR = (220, 150, 80)
SATURN_COLOR = (250, 210, 150)
URANUS_COLOR = (70, 100, 200)
NEPTUNE_COLOR = (70, 100, 200)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Solar System")

STARS = []
for _ in range(500):
    x = random.randrange(0, SIM_WIDTH)
    y = random.randrange(0, SCREEN_HEIGHT)
    size = random.choice([1, 1, 1, 2])
    STARS.append(((x, y), size))


def draw_star_field(screen, offset_x, offset_y):
    for pos, size in STARS:
        star_x = pos[0] - offset_x * 0.05
        star_y = pos[1] - offset_y * 0.05

        star_x %= SIM_WIDTH
        star_y %= SCREEN_HEIGHT

        color = WHITE if size == 2 else (180, 180, 180)
        pygame.draw.circle(screen, color, (int(star_x), int(star_y)), size)


class ControlPanel:
    def __init__(self):
        self.AU = Planet.AU
        self.zoom_level = 1.0
        self.speed_factor = 1.0
        
        self.focused_planet_name = 'Sun'

        self.show_orbits = True
        self.show_names = True
        self.running = True

        self.ui_elements = self._setup_ui_elements()

    def _setup_ui_elements(self):
        elements = {}

        y_start = 50
        padding = 30

        elements['SPEED_TITLE'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, SIDEBAR_WIDTH - 20, 20),
                                 'type': 'text', 'text': "SPEED(*1.0)", 'font': FONT_MEDIUM}
        
        y_start += padding
        elements['SPEED_DOWN'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, 60, 25), 'type': "button", 'text': 'Speed -'}
        elements["SPEED_UP"] = {'rect': pygame.Rect(SIM_WIDTH + SIDEBAR_WIDTH - 70, y_start, 60, 25), 'type': 'button', 'text': 'Speed +'}
        
        y_start += padding + 5
        
        elements['ZOOM_TITLE'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, SIDEBAR_WIDTH - 20, 20),
                                 'type': 'text', 'text': "ZOOM(x1.0)", 'font': FONT_MEDIUM}
        
        y_start += padding

        elements['ZOOM_OUT'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, 60, 25), 'type': "button", 'text': 'Zoom -'}
        elements["ZOOM_IN"] = {'rect': pygame.Rect(SIM_WIDTH + SIDEBAR_WIDTH - 70, y_start, 60, 25), 'type': 'button', 'text': 'Zoom +'}
        y_start += padding + 10

        elements['CAMERA_TITLE'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, SIDEBAR_WIDTH - 20, 20),
                                     'type': 'text', 'text': 'CAMERA VIEWPORT', 'font': FONT_MEDIUM}
        
        y_start += padding


        planet_names = ['Sun', "Mercury", "Venus", "Earth", "Mars"]
        
        x_offset = 10
        width = (SIDEBAR_WIDTH - 35) // 5
        for name in planet_names:
            rect = pygame.Rect(SIM_WIDTH + x_offset, y_start, width, 25)
            elements[f'FOCUS_{name.upper()}'] = {'rect': rect, "type": 'focus_button', 'text': name}
            x_offset += width + 5
        y_start += padding


        planet_names_2 = ['Jupiter', 'Saturn', "Uranus", "Neptune"]
        x_offset = 10
        width = (SIDEBAR_WIDTH - 30) // 4 - 2
        for name in planet_names_2:
            rect = pygame.Rect(SIM_WIDTH + x_offset, y_start, width, 25)
            elements[f'FOCUS_{name.upper()}'] = {'rect': rect, 'type': 'focus_button', 'text': name}
            x_offset += width + 5
        y_start += padding + 10


        elements['TOGGLE_PAUSE'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, (SIDEBAR_WIDTH - 30)//2, 25), 'type': 'toggle', 'text': 'Pause'}
        elements['TOGGLE_ORBITS'] = {'rect': pygame.Rect(SIM_WIDTH + SIDEBAR_WIDTH // 2 + 5, y_start, (SIDEBAR_WIDTH - 30)//2, 25), 'type': 'toggle', 'text': 'Orbits'}
        y_start += padding

        elements['TOGGLE_NAMES'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, (SIDEBAR_WIDTH - 30)//2, 25), 'type': 'toggle', 'text': 'Names'}
        elements['RESET_BTN'] = {'rect': pygame.Rect(SIM_WIDTH + SIDEBAR_WIDTH // 2 + 5, y_start, (SIDEBAR_WIDTH - 30)//2, 25), 'type': 'button', 'text': 'RESET'}

        y_start += padding + 15

        elements['INFO_TITLE'] = {'rect': pygame.Rect(SIM_WIDTH + 10, y_start, SIDEBAR_WIDTH - 20, 20),
                                 'type': 'text', 'text': 'SELECTED INFO', 'font': FONT_MEDIUM}
        
        return elements
    
    def draw(self, screen, planets):

        sidebar_rect = pygame.Rect(SIM_WIDTH, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(screen, DARK_GRAY, sidebar_rect)
        pygame.draw.line(screen, (50, 50, 50), (SIM_WIDTH, 0), (SIM_WIDTH, SCREEN_HEIGHT), 1)
        
        title_text = FONT_LARGE.render("SYSTEM CONTROLS", True, ACCENT_COLOR)
        screen.blit(title_text, (SIM_WIDTH + SIDEBAR_WIDTH // 2 - title_text.get_width() // 2, 10))
        
        self.ui_elements['SPEED_TITLE']['text'] = f'SPEED (x{self.speed_factor:.1f})'
        self.ui_elements['ZOOM_TITLE']["text"] = f'ZOOM (x{self.zoom_level:.1f})'

        for key, element in self.ui_elements.items():
            rect = element.get('rect')
            if not rect: continue

            text = element['text']
            
            if element["type"] == 'text':
                rendered_text = FONT_MEDIUM.render(text, True, WHITE)
                screen.blit(rendered_text, (rect.x, rect.y))
            
            elif element['type'] in ('button', 'focus_button'):
                is_focused = (element['type'] == 'focus_button' and text == self.focused_planet_name)

                color = ACCENT_COLOR if is_focused else BUTTON_COLOR
                pygame.draw.rect(screen, color, rect, border_radius=5)

                rendered_text = FONT_SMALL.render(text, True, DARK_GRAY if is_focused else WHITE)
                screen.blit(rendered_text, (rect.x + rect.width // 2 - rendered_text.get_width() // 2,
                                             rect.y + rect.height // 2 - rendered_text.get_height() // 2))
                
            elif element['type'] == "toggle":
                is_active = (key == 'TOGGLE_ORBITS' and self.show_orbits) or \
                            (key == "TOGGLE_NAMES" and self.show_names) or \
                            (key == "TOGGLE_PAUSE" and not self.running)
                
                color = ACCENT_COLOR if is_active else (100, 100, 100)
                fill_color = ACCENT_COLOR if is_active else DARK_GRAY

                pygame.draw.rect(screen, fill_color, rect, border_radius=5)
                pygame.draw.rect(screen, color, rect, 1, border_radius=5)


                rendered_text = FONT_SMALL.render(text, True, DARK_GRAY if is_active else WHITE)
                screen.blit(rendered_text, (rect.x + rect.width // 2 - rendered_text.get_width() // 2,
                rect.y + rect.height // 2 - rendered_text.get_height() // 2))

        self._draw_info_panel(screen, planets)


    def _draw_info_panel(self, screen, planets):
        target_planet = next((p for p in planets if p.name == self.focused_planet_name), None)
        if not target_planet: return

        info_title_rect = self.ui_elements['INFO_TITLE']['rect']
        y_offset = info_title_rect.y + info_title_rect.height + 10


        line_height = 18

        info_lines = [
            f"Planet: {target_planet.name}",
            f'Mass: {target_planet.mass:.2e} kg',
            f"Radius: {target_planet.radius * 1000} km (Aesthetic)"
        ]

        if not target_planet.sun:
            distance_au = target_planet.distance_to_sun / self.AU
            vel_mag = math.sqrt(target_planet.x_vel**2 + target_planet.y_vel**2) / 1000

            info_lines.extend([
                f"Distance: {distance_au:.3f} AU",
                f"Orbital_Vel: {vel_mag:.2f} km/s",
                f"X-pos: {target_planet.x / self.AU:.2f} AU",
                f"Y-pos: {target_planet.y/self.AU:.2f} AU",
            ])
        

        for line in info_lines:
            text = FONT_SMALL.render(line, True, WHITE)
            screen.blit(text, (SIM_WIDTH + 10, y_offset))
            y_offset += line_height

    def handle_click(self,pos, planets):
        for key, element in self.ui_elements.items():
            rect = element.get('rect')
            if rect and rect.collidepoint(pos):
                if key == "SPEED_DOWN":
                    self.speed_factor = max(0.1, round(self.speed_factor - 0.1, 1 ))
                elif key == 'SPEED_UP':
                    self.speed_factor = min(5.0, round(self.speed_factor + 0.1, 1))
                elif key == "ZOOM_OUT":
                    self.zoom_level = max(0.1, round(self.zoom_level - 0.1, 1))
                elif key=="ZOOM_IN":
                    self.zoom_level = min(10.0, round(self.zoom_level + 0.1, 1))
                elif key == "TOGGLE_ORBITS":
                    self.show_orbits = not self.show_orbits
                elif key == "TOGGLE_NAMES":
                    self.show_names = not self.show_names
                elif key == "TOGGLE_PAUSE":
                    self.running = not self.running
                elif key == "RESET_BTN":
                    return setup_planets()
                elif key.startswith("FOCUS_"):
                    self.focused_planet_name = element['text']

        return planets
    

class Planet():
    AU = 149.6e9
    G = 6.67428e-11
    SCALE_BASE = 250 / AU
    TIMESTEP_BASE = 3600*24
    def __init__(self, x, y, radius, color, mass, name):
        self.x = x 
        self.y = y
        self.radius = radius
        self.mass = mass
        self.name = name
        self.color = color


        self.orbit = []
        self.sun = False
        self.distance_to_sun = 0
        self.x_vel = 0
        self.y_vel = 0
    
    def draw(self, screen, controls, focused_planet):
        current_scale = self.SCALE_BASE * controls.zoom_level
        center_x = SIM_WIDTH / 2
        center_y = SCREEN_HEIGHT / 2 

        camera_x = focused_planet.x * current_scale
        camera_y = focused_planet.y * current_scale

        x_screen = self.x * current_scale + center_x - camera_x
        y_screen = self.y * current_scale + center_y - camera_y


        on_screen = 0 < x_screen < SIM_WIDTH and 0 < y_screen < SCREEN_HEIGHT

        
        if controls.show_orbits and len(self.orbit) > 1:
            updated_points = []
            for point in self.orbit[max(1, len(self.orbit) - 300):]:
                ox, oy = point
                ox_s = ox * current_scale + center_x - camera_x
                oy_s = oy * current_scale + center_y - camera_y
                updated_points.append((int(ox_s), int(oy_s)))

            if len(updated_points) > 1 and not self.sun:
                pygame.draw.lines(screen, self.color, False, updated_points, 1)

        if on_screen:
            display_radius = self.radius * (1 + controls.zoom_level * 0.1)
            pygame.draw.circle(screen, self.color, (int(x_screen), int(y_screen)), int(display_radius))

            if controls.show_names and not self.sun:
                distance_au = self.distance_to_sun / self.AU
                text = f"{self.name} ({distance_au:.3f} AU)"
                distance_text = FONT_SMALL.render(text, True, WHITE)
                text_x = int(x_screen - distance_text.get_width() / 2)
                text_y = int(y_screen - display_radius - distance_text.get_height() - 5)
                screen.blit(distance_text, (text_x, text_y))
            elif self.sun:
                text = "SUN"
                sun_text = FONT_MEDIUM.render(text, True, self.color)
                screen.blit(sun_text, (int(x_screen - sun_text.get_width() / 2), int(y_screen - self.radius - 20)))



    def attraction(self, other):
        distance_x = other.x - self.x 
        distance_y = other.y - self.y
        distance = math.sqrt(distance_x **2 + distance_y**2)

        if distance == 0: return 0, 0

        if other.sun:
            self.distance_to_sun = distance

        force = self.G * self.mass * other.mass / distance**2
        theta = math.atan2(distance_y, distance_x)
        force_x = math.cos(theta) * force
        force_y = math.sin(theta) * force
        return force_x, force_y
    
    def update_positon(self, planets, controls):
        if self.sun or not controls.running:
            return
        
        total_fx = total_fy = 0
        for planet in planets:
            if self == planet:
                continue


            fx, fy = self.attraction(planet)
            total_fx += fx
            total_fy += fy

        TIMESTEP = self.TIMESTEP_BASE * controls.speed_factor
        self.x_vel += total_fx / self.mass * TIMESTEP
        self.y_vel += total_fy / self.mass * TIMESTEP

        self.x += self.x_vel * TIMESTEP
        self.y += self.y_vel * TIMESTEP

        self.orbit.append((self.x, self.y))


def setup_planets():
        
    sun = Planet(0, 0, 30, SUN_COLOR, 1.98892e30, "Sun")
    sun.sun = True

    mercury = Planet(0.387 * Planet.AU, 0, 8, MERCURY_COLOR, 3.30e23, "Mercury")
    mercury.y_vel = -47.4e3


    venus = Planet(0.723 * Planet.AU, 0, 14, VENUS_COLOR, 4.8685e24, "Venus")
    venus.y_vel = -35.02e3

    earth = Planet(-1 * Planet.AU, 0, 16, EARTH_COLOR, 5.9742e24, "Earth")
    earth.y_vel = 29.78e3


    mars = Planet(-1.524 * Planet.AU, 0, 12, MARS_COLOR, 6.39e23, "Mars")
    mars.y_vel = 24.077e3

    jupiter = Planet(5.2 * Planet.AU, 0, 24, JUPITER_COLOR, 1.898e27, "Jupiter")
    jupiter.y_vel = -13.07e3

    saturn = Planet(-9.5 * Planet.AU, 0, 20, SATURN_COLOR, 5.683e26, "Saturn")
    saturn.y_vel = 9.8e3


    uranus = Planet(19.2 * Planet.AU, 0, 18, URANUS_COLOR, 8.681e25, "Uranus")
    uranus.y_vel = 6.8e3

    neptune = Planet(-30.1 * Planet.AU, 0, 18, NEPTUNE_COLOR, 1.024e26, "Neptune")
    neptune.y_vel = 5.43e3

    return [sun, mercury, venus, earth, mars, jupiter, saturn, uranus, neptune]
    
def main():
    run = True
    planets = setup_planets()
    controls = ControlPanel()

    while run:
        focused_planet = next((p for p in planets if p.name == controls.focused_planet_name), planets[0])
        clock.tick(FPS)
        screen.fill(DARK_GRAY)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    new_planets = controls.handle_click(event.pos, planets)
                    if new_planets is not None:
                        planets = new_planets

        current_scale = Planet.SCALE_BASE * controls.zoom_level
        
        star_offset_x = focused_planet.x * current_scale
        star_offset_y = focused_planet.y * current_scale

        draw_star_field(screen, star_offset_x, star_offset_y)

        for planet in planets:
            if controls.running:
                planet.update_positon(planets, controls)

            planet.draw(screen, controls, focused_planet)

        controls.draw(screen, planets)

        pygame.display.update()

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()


