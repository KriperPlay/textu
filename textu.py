from tqdm import tqdm
import click
import time
import re

import themes

from PIL import Image, ImageDraw, ImageFont

FONT = "GoogleSans.ttf"
FONT_SIZE = 20

text_width: int = 0
text_height: int = 0
text: str = ""
text_x: int = 30
text_y: int = 20

_y0: int = 0

img = None
draw = None
font = None

def draw_window(img_size: tuple, rect_size: tuple) -> None:
	global text_x, text_y, _y0
	
	img_width = img_size[0]
	img_height = img_size[1]
	rect_width = rect_size[0]
	rect_height = rect_size[1]
	
	x0 = (img_width - rect_width) // 2
	y0 = (img_height - rect_height) // 2
	_y0 = y0
	
	text_x += x0
	text_y += y0
	
	x1 = x0 + rect_width - 1
	y1 = y0 + rect_height - 1
	
	draw.rounded_rectangle([x0, y0, x1, y1+100], fill=themes.THEME["window"], radius=16) # 255, 120, 90

def text_size(file: str) -> None:
	global text_height, text_width, text
	
	with open(file,'r') as f:
		text = f.read()
	
	text_height = (text.count("\n")+1) * FONT_SIZE
	text_width = (len(max(text.splitlines(), key=len))) * FONT_SIZE
	
def draw_text(_text:str) -> list:
	global text_y
	local_x = text_x
	
	_text = re.split(r"(\s+)", _text)
	text_color = []
	
	for word in _text:
		if themes.KEYWORDS.get(word) != None:
			text_color.append( (word, themes.KEYWORDS.get(word)) )
		else:
			text_color.append( (word, themes.THEME["text"]) )
	
	for word, color in text_color:
		draw.text((local_x, text_y), word, font=font, fill=color)
		local_x += draw.textlength(word, font=font)

@click.command()
@click.argument("file", type=click.Path(exists=True, dir_okay=False), default="")
@click.option("-l", "--label", default="", show_default=True, help="A caption above the window.")
@click.option("-o", "--output", type=click.Path(dir_okay=False), default=None, help="Save to a file instead of displaying.")
def main(file: str, label: str, output: str) -> None:
	"""Renders code from a FILE as images, complete with a window frame."""
	global img, draw, font, text_y
	
	text_size(file)
	
	img = Image.new("RGB", (text_width*2,(text_height*4)+100), themes.THEME["background"])
	draw = ImageDraw.Draw(img)
	font = ImageFont.truetype(FONT, size=FONT_SIZE*3)
	
	draw_window((img.width,img.height-100), (text_width*1.5, int(text_height*3.5)-100))
	
	draw.text( ( (img.width//2-draw.textlength(label, font=font)//2 ), _y0-70), label, font=font, fill=themes.THEME["label"])
	
	for line in tqdm(text.splitlines(), desc="Rendering of strings", unit="strings"):
		draw_text(line)
		text_y += 60
	
	if output:
		img.save(output)
		click.echo(f"Saved: {output}")
	else:
		img.show()

if __name__ == "__main__":
	main()