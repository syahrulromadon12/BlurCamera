# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-07-11

### Added
- MIT License
- Build system configuration in `pyproject.toml`
- Console script entry point `blurcamera`
- `opencv-python` to `requirements.txt` for consistency
- This changelog file

### Changed
- Updated `README.md` with complete installation and usage instructions
- Version bumped to 0.2.0

### Fixed
- Synchronized dependencies between `requirements.txt` and `pyproject.toml`

## [0.1.0] - 2026-07-11

### Added
- Initial release
- Hand gesture detection using MediaPipe
- Real-time Gaussian blur based on gestures
- Support for 6 gestures: pointing, middle finger, peace, love, fist, normal
- Multi-hand support with strongest blur selection
- Gesture smoothing using sliding window (deque + Counter)
- HUD overlay with gesture labels
