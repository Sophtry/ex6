#################################################################
# FILE : image_editor.py
# WRITER : Sophia_Rukhadze , sophiarukhadze , 345644744
# EXERCISE : intro2cs ex6 2025
# DESCRIPTION: A simple program that allows us to change( blur, resize, etc.)
# images with the help of multiple functions
# WEB PAGES I USED: https://www.geeksforgeeks.org/maths/what-is-bilinear-interpolation/
# https://www.geeksforgeeks.org/electronics-engineering/differentiate-between-grayscale-and-rgb-images/
# https://www.geeksforgeeks.org/python/working-images-python/
#################################################################

##############################################################################
#                                   Imports                                  #
##############################################################################
from ex6_helper import *
from typing import Optional

##############################################################################
#                                  Functions                                 #
##############################################################################


# with this function we will take a colored image(3D) and return
# a list of 2D image
def separate_channels(image):
    #image[row][col][channel]
    rows = len(image) # the height of the image
    cols = len(image[0])  #the width of the image
    num_of_channels = len(image[0][0])
    # making a list of number_of_channels, each grid is rows * cols filled with 0
    channels = [[[0]*cols for _ in range(rows)] for _ in range(num_of_channels)]

    for i in range(rows):
        for j in range(cols):
            for k in range(num_of_channels):
                channels[k][i][j] = image[i][j][k] #k is the channel, i - the row, j - column

    return channels


# in this function we will take a single channel image and turn it into
# a colored image
def combine_channels(channels):
    #channels[channel][row][col]
    num_of_channels = len(channels) #the channels
    rows = len(channels[0]) #the height
    cols = len(channels[0][0]) #the width
    image = [[[0]*num_of_channels for _ in range(cols)] for _ in range(rows)]

    for i in range(rows):
        for j in range(cols):
            for k in range(num_of_channels):
                image[i][j][k] = channels[k][i][j]

    return image

# in this function we will take a colored image and convert it to
# a grayscale one
def RGB2grayscale(colored_image):
    # colored image - rows x cols x 3 into rows x cols
    rows = len(colored_image)
    cols = len(colored_image[0])
    # building an empty grayscale image with zeros
    gray_image = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        for j in range(cols):
            R, G, B = colored_image[i][j]
            #converting with the help of the formula with a weighted avg
            gray = round(R*0.299 + G*0.587 + B*0.114)
            gray_image[i][j] = gray

    return gray_image

# with this function we will create a small matrix that will
# be blurring pixels
def blur_kernel(size):
    value = 1/ (size**2)
    kernel = [[value for _ in range(size)] for _ in range(size)]
    return kernel


# this function produces a blurred image with the help of a kernel
def apply_kernel(image, kernel):
    rows = len(image)
    cols = len(image[0])
    kernel_size = len(kernel)
    # offset = the distance from the centre to the edge
    offset = kernel_size // 2

    blurred_image = [[0] * cols for _ in range(rows)]

    for i in range(rows): #image coordinates
        for j in range(cols):
            total = 0.0
            for ki in range(kernel_size): #kernel coordinates
                for kj in range(kernel_size):
                    # mapping kernel cell with center padding
                    image_row = i + ki - offset
                    image_col = j + kj - offset

                    if (image_row < 0 or image_row >= rows or
                        image_col < 0 or image_col >= cols):
                        sample = image[i][j]

                    else:
                        sample = image[image_row][image_col]

                    weight = kernel[ki][kj]
                    total += sample * weight

            #rounding up and clamping to [0, 255]
            value = round(total)
            if value < 0:
                value = 0
            elif value > 255:
                value = 255

            blurred_image[i][j] = value

    return blurred_image


# this function is given a (y,x) position and returns the pixel value
# by blending the four neighboring pixels
def bilinear_interpolation(image, y, x):
    rows = len(image)
    cols = len(image[0])

    #the corners around (y,x)
    y0 = int(y)
    x0 = int(x)
    y1 = min(y0 + 1, rows - 1)
    x1 = min(x0 + 1, cols - 1)


    # offsets
    dy = y - y0 # vertical offset
    dx = x - x0 # horizontal offset

    # the 4 neighbors
    a = image[y0][x0] # in the top left
    b = image[y1][x0] # in the bottom left
    c = image[y0][x1] # in the top right
    d = image[y1][x1] # in the bottom right

    # bilinear blend
    value = (a * (1 - dx) * (1 - dy) +
             b * dy * (1 - dx) +
             c * dx * (1 - dy) +
             d * dx * dy)

    return max(0, min(255, round(value)))


# in this function we will be resizing a single channel image
# using bilinear interpolation
def resize(image, new_height, new_width):
    old_height = len(image)
    old_width = len(image[0])

    #avoiding division by 0
    y_index_span = (new_height -1) if new_height > 1 else 1
    x_index_span = (new_width -1) if new_width > 1 else 1

    new_img = [[0] * new_width for _ in range(new_height)]

    for y_new_img in range(new_height):
        # corner to corner mapping
        y_old_img = y_new_img * (old_height - 1) / y_index_span

        for x_new_img in range(new_width):
            x_old_img = x_new_img * (old_width - 1) / x_index_span

            new_img[y_new_img][x_new_img] = bilinear_interpolation (image, y_old_img, x_old_img)


    return new_img

# rotating a single channel
def rotate_single_channel(image, direction):
    height = len(image)
    width = len(image[0])

    #after a 90 degrees rotation size = width x height
    rotated_img = [[0] * height for _ in range(width)]

    if direction == 'R': #moving clockwise
        for i in range(height): #row
            for j in range(width): #col
                new_row = j
                new_col = height - 1 - i
                rotated_img[new_row][new_col] = image[i][j]

    elif direction == 'L' : # moving counterclockwise
        for i in range(height):
            for j in range(width):
                new_row = width - 1 - j
                new_col = i
                rotated_img[new_row][new_col] = image[i][j]

    else:
        return None # if there is an invalid direction

    return rotated_img


# rotating that supports both grayscale and colored images
def rotate_90(image, direction):
    first_pixel = image[0][0]

    # if it is a colored image [R, G, B]
    if type(first_pixel) == list:
        channels = separate_channels(image)
        rotated = [rotate_single_channel(channel, direction) for channel in channels]
        return combine_channels(rotated)

    # if it is grayscale
    return rotate_single_channel(image, direction)


# this function gets the edges of the image
def get_edges(image, blur_size, block_size, c):
    #blurring the image
    blurred_image = apply_kernel(image, blur_kernel(blur_size))

    height = len(blurred_image)
    width = len(blurred_image[0])
    window_radius = block_size // 2 # half of the neighborhood size

    #starting with white
    edges = [[255] * width for _ in range(height)]

    for row in range(height):
        for col in range(width):
            sum_values = 0.0
            num_values =0

            for row_offset in range(-window_radius, window_radius + 1):
                for col_offset in range(-window_radius, window_radius + 1):
                    neighbor_row = row + row_offset
                    neighbor_col = col + col_offset

                    #center padding
                    if (neighbor_row < 0 or neighbor_row >= height or
                        neighbor_col < 0 or neighbor_col >= width):
                        neighbor_value = blurred_image[row][col]

                    else:
                        neighbor_value = blurred_image[neighbor_row][neighbor_col]

                    sum_values += neighbor_value
                    num_values += 1

            #average brightness of the neighborhood window
            local_mean = sum_values / num_values
            threshold = local_mean - c

            # if it is darker than the threshold - black(0). otherwise - white(255)
            edges[row][col] = 0 if blurred_image[row][col] < threshold else 255

    return edges


# quantize a grayscale image
def quantize(image, N): #N - the number of levels
    rows = len(image)
    cols = len(image[0])
    quantized_image = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        for j in range(cols):
            quant_level = int(image[i][j] * N / 256)
            quant_value = round(quant_level * 255 / (N-1))
            quantized_image[i][j] = quant_value

    return quantized_image

# quantize a colored image
def quantize_colored_image(image, N):
    channels = separate_channels(image)
    quant_channels = [quantize(channel, N) for channel in channels]
    return combine_channels(quant_channels)


if __name__ == '__main__':
    import sys # standard library module

    #expecting 1 argument - the image path
    if len(sys.argv) != 2:
        print('Usage: python image_editor.py <image>')
        sys.exit(1) #quitting the program

    # the path the user typed after the script name
    image_path = sys.argv[1]

    try :
        current_image = load_image(image_path)
    except:
        print('Error: unable to process image')
        sys.exit(1)

    # checking whether the image is colored
    def colored(image):
        return type(image[0][0]) == list # [R, G, B]

    # choosing an action
    while True:
        print('These are the options !:')
        print('1. To grayscale')
        print('2. To blur')
        print('3. To resize')
        print('4. To rotate 90(L or R)')
        print('5. To get edges')
        print('6. To quantize')
        print('7. To show the image')
        print('8. To save and exit')

        choice = input('Enter your choice: ').strip()

        # grayscale
        if choice == '1':
            if colored(current_image):
                current_image = RGB2grayscale(current_image)
                print('Converted to grayscale')

            else:
                print('The current image is already a grayscale image')

        # blur
        elif choice == '2':
            kernel_size = input('Enter the kernel size (odd and bigger than 0): ').strip()
            if not kernel_size.isdigit():
                print('Error: Kernel size must be an integer.')
                continue

            size = int(kernel_size)
            if size <= 0 or size % 2 == 0:
                print('Error: Kernel size must be a positive and odd integer.')
                continue

            kernel = blur_kernel(size)
            if colored(current_image):
                channels = separate_channels(current_image)
                channels = [apply_kernel(channel, kernel) for channel in channels]
                current_image = combine_channels(channels)

            else:
                current_image = apply_kernel(current_image, kernel)

            print('Blurred image done.')


        # resize
        elif choice == '3':
            dimensions = input('Enter the dimensions (height, width): ').strip()
            if "," not in dimensions:
                print('Error: Dimensions must be a comma-separated list.')
                continue

            parts = dimensions.split(',', 1)
            a = parts[0].strip()
            b = parts[1].strip()

            if not (a.isdigit() and b.isdigit()):
                print('Error: Dimensions must be positive integers.')
                continue

            new_height = int(a)
            new_width = int(b)

            if new_height < 1 or new_width < 1:
                print('Error: Dimensions must be bigger or equal to 1.')
                continue

            if colored(current_image):
                channels = separate_channels(current_image)
                channels = [resize(channel, new_height, new_width) for channel in channels]
                current_image = combine_channels(channels)

            else:
                current_image = resize(current_image, new_height, new_width)

            print(f'Resized image to {new_height} x {new_width}.')


        # rotation
        elif choice == '4':
            direction = input('Enter the direction (R or L): ').strip().upper()
            if direction not in ('R', 'L'):
                print('Error: Direction must be "R" or "L".')
                continue

            current_image = rotate_90(current_image, direction)
            print(f'Rotated the image 90 degrees to  {direction}.')


        # edges
        elif choice == '5':
            size = input('Enter the blur size, the block size and c: ').strip()
            if "," not in size:
                print('Error: please use three comma-separated values.')
                continue

            parts = [p.strip() for p in size.split(',')]
            if len(parts) != 3:
                print('Error: please use three comma-separated values.')
                continue

            if not (parts[0].isdigit() and parts[1].isdigit()):
                print('Error: blur size and block size must be positive integers')
                continue


            blur_size = int(parts[0])
            block_size = int(parts[1])

            try:
                c = float(parts[2])

            except ValueError:
                print('Error: c must be a number.')
                continue

            if blur_size <= 0 or blur_size % 2 == 0 or block_size <= 0 or block_size % 2 == 0:
                print('Error: blur size and block size must be positive and integers.')
                continue

            result = current_image
            if colored(result):
                result = RGB2grayscale(result)

            current_image = get_edges(result, blur_size, block_size, c)
            print(f'Edges computed for {blur_size} x {block_size} blocks.')


        # quantize
        elif choice == '6':
            size = input('N(levels per channel, integer bigger than 1): ').strip()
            if not size.isdigit():
                print('Error: N must be a positive integer.')
                continue

            N=int(size)
            if N <= 1:
                print('Error: N must be a positive integer bigger than 1.')
                continue


            if colored(current_image):
                current_image = quantize_colored_image(current_image, N)

            else:
                current_image = quantize(current_image, N)

            print(f'Quantized image to {N} levels per channel.')

        # showing the image
        elif choice == '7':
            try:
                show_image(current_image)

            except Exception as e:
                print('Error: ' + str(e))


        # saving the image
        elif choice == '8':
            save_path = input('Enter the save path: ').strip()

            try:
                save_image(current_image, save_path)
                print('Image saved to ' + save_path)

            except Exception as e:
                print('Error: ' + str(e))

            break


        else:
            print('Invalid choice. Please enter a valid choice.')




