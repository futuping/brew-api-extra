cask "kiri" do
  arch arm: "arm64", intel: "x86_64"

  version "0.3.3"
  sha256 arm:   "9fa1a79908d6f719a1070e471db1b5320834841bd7a025b0222cbe627d0ed85b",
         intel: "441ebc9aa15e74fb92dfa91061f0a6a755704d2769bdb193f15b7db502154f68"

  url "https://github.com/libracoder/kiri/releases/download/v#{version}/Kiri-#{version}-#{arch}.dmg"
  name "Kiri"
  desc "Container runtime compatible with the Docker CLI, Compose and buildx"
  homepage "https://runkiri.com/"

  auto_updates true
  depends_on macos: ">= :monterey"

  app "Kiri.app"
end
