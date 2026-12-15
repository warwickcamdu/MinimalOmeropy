"""Create maximum intensity projections from OMERO images.

This module loads image planes from an OMERO server, creates maximum intensity
projections, and optionally saves the result locally or back to OMERO.

If image has multiple time points or channels, only first with be used by default.
"""

import argparse
import getpass
from pathlib import Path

import numpy as np
from omero.gateway import BlitzGateway
from tifffile import imwrite


def load_z_stack(image, channel, timepoint):
    """Load all planes in a Z stack for one channel and timepoint.

    :param image: OMERO image whose pixels should be loaded.
    :type image: omero.gateway.ImageWrapper
    :param channel: Channel index of the planes to load.
    :type channel: int
    :param timepoint: Timepoint index of the planes to load.
    :type timepoint: int
    :return: NumPy array containing the Z-stack planes.
    :rtype: numpy.ndarray
    """
    zct_list = [(z, channel, timepoint) for z in range(image.getSizeZ())]
    pixels = image.getPrimaryPixels()
    return np.asarray(list(pixels.getPlanes(zct_list)))


def maximum_intensity_projection(image, channel=0, timepoint=0):
    """Create a maximum intensity projection for an OMERO image.

    :param image: OMERO image to project.
    :type image: omero.gateway.ImageWrapper
    :param channel: Channel index to project, defaults to ``0``.
    :type channel: int
    :param timepoint: Timepoint index to project, defaults to ``0``.
    :type timepoint: int
    :return: Two-dimensional maximum intensity projection.
    :rtype: numpy.ndarray
    :raises ValueError: If the requested Z stack contains no planes.
    """
    stack = load_z_stack(image, channel, timepoint)
    if stack.size == 0:
        raise ValueError("The requested Z stack contains no planes")
    return np.max(stack, axis=0)


def save_to_omero(connection, image, mip, channel):
    """Save a maximum intensity projection as a new OMERO image.

    :param connection: Connected OMERO gateway connection.
    :type connection: omero.gateway.BlitzGateway
    :param image: Source OMERO image.
    :type image: omero.gateway.ImageWrapper
    :param mip: Two-dimensional maximum intensity projection.
    :type mip: numpy.ndarray
    :param channel: Source channel index to preserve in the new image.
    :type channel: int
    :return: Newly created OMERO image wrapper.
    :rtype: omero.gateway.ImageWrapper
    """
    name = f"{image.getName()}_MIP"
    description = f"Maximum intensity projection of OMERO image {image.getId()}"
    dataset = image.getParent()

    try:
        return connection.createImageFromNumpySeq(
            iter([mip]),
            name,
            sizeZ=1,
            sizeC=1,
            sizeT=1,
            description=description,
            dataset=dataset,
            sourceImageId=image.getId(),
            channelList=[channel],
        )
    except Exception as exc:
        if exc.__class__.__name__ == "SecurityViolation":
            raise PermissionError(
                "OMERO could not save the projection because your account does "
                "not have permissions to create a new image. Ask the OMERO " \
                "administrator or use --filename to save the projection locally."
            ) from None
        raise RuntimeError(f"OMERO could not save the projection: {exc}") from None


def parse_args():
    """Parse command-line arguments for the projection tool.

    :return: Parsed command-line arguments.
    :rtype: argparse.Namespace
    """
    parser = argparse.ArgumentParser(
        description="Create a maximum intensity projection from an OMERO image."
    )
    parser.add_argument("username", help="OMERO username")
    parser.add_argument("image_id", type=int, help="Source OMERO image ID")
    parser.add_argument("--filename", help="Save the projection as a local TIFF")
    parser.add_argument("--channel", type=int, default=0, help="Channel index (default: 0)")
    parser.add_argument("--timepoint", type=int, default=0, help="Timepoint index (default: 0)")
    parser.add_argument("--host", default="camdu.warwick.ac.uk", help="OMERO server host")
    parser.add_argument("--port", type=int, default=4064, help="OMERO server port")
    parser.add_argument("--password", default="public", help="OMERO password")
    return parser.parse_args()


def main():
    """Run the OMERO projection workflow from command-line arguments.

    :raises RuntimeError: If the OMERO connection fails or the source image is
        unavailable.
    """
    args = parse_args()
    
    if args.username != "public":
        password = getpass.getpass("Password: ")
    else:
        password = args.password
        

    connection = BlitzGateway(
        args.username,
        password,
        host=args.host,
        port=args.port,
    )

    try:
        if not connection.connect():
            raise RuntimeError("Could not connect to OMERO")

        image = connection.getObject("Image", args.image_id)
        if image is None:
            raise RuntimeError(f"Image {args.image_id} was not found")

        mip = maximum_intensity_projection(image, args.channel, args.timepoint)

        if args.filename:
            filename = Path(args.filename)
            if filename.suffix.lower() not in (".tif", ".tiff"):
                filename = filename.with_suffix(".tif")
            imwrite(filename, mip)
            print(f"Saved maximum intensity projection to {filename}")
        else:
            try:
                result = save_to_omero(connection, image, mip, args.channel)
            except (PermissionError, RuntimeError) as exc:
                print(f"Error: {exc}")
                return
            print(f"Saved maximum intensity projection to OMERO image {result.getId()}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
