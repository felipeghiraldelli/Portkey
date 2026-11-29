// SPDX-License-Identifier: GPL-3.0-or-later
// Madeira Converter Exception: see LICENSE-EXCEPTION.md
//
//  PortkeyGameFiles.swift
//  Portkey
//
//  Files a game's recommendation places beside its program before each start:
//  the app bundle's portkey-game-files/<GameRecommendation.gameFiles>/, copied
//  into the folder of the entry's program (Harry Potter and the Prisoner of
//  Azkaban: d3d8to9's d3d8.dll and cnc-ddraw's ddraw.dll and ddraw.ini, which its
//  list's WINEDLLOVERRIDES loads before Wine's). So a game copied into the
//  library starts without copying anything by hand.
//
//  A missing file is copied. A file already there with the same bytes is left.
//  A different file of the same name is replaced only when Portkey placed the
//  one there (its SHA-256 is recorded), so a newer bundled version replaces an
//  older one; a file the player put there is kept, and logged.
//  Licences: portkey-game-files/licenses/.
//

import CryptoKit
import Foundation

enum PortkeyGameFiles {
    /// What Portkey placed: [lowercased host path: SHA-256 hex].
    private static let placedKey = "portkey.gamefiles.placed"

    static var bundleRoot: URL? {
        Bundle.main.url(forResource: "portkey-game-files", withExtension: nil)
    }

    /// Places the entry's game files, if its recommendation names any. Never throws:
    /// a failure is logged and the game starts as it would have.
    static func place(for entry: LibraryEntry) {
        guard entry.desktop != true,
              let name = GameRecommendations.recommendation(for: entry)?.gameFiles,
              let source = bundleRoot?.appendingPathComponent(name, isDirectory: true),
              let program = LibraryEntry.hostURL(ofWindowsPath: entry.windowsPath) else { return }
        let target = program.deletingLastPathComponent()
        let fm = FileManager.default
        guard let files = try? fm.contentsOfDirectory(at: source, includingPropertiesForKeys: nil) else {
            LogStore.shared.log("[portkey-files] \(name): no bundled files at \(source.path)")
            return
        }
        var placed = UserDefaults.standard.dictionary(forKey: placedKey) as? [String: String] ?? [:]
        var copied = 0, kept = 0, same = 0
        for file in files where !file.hasDirectoryPath {
            guard let data = try? Data(contentsOf: file) else { continue }
            let hash = sha256(data)
            let dest = existing(file.lastPathComponent, in: target)
                ?? target.appendingPathComponent(file.lastPathComponent)
            let key = dest.path.lowercased()
            if let current = try? Data(contentsOf: dest) {
                let currentHash = sha256(current)
                if currentHash == hash { same += 1; placed[key] = hash; continue }
                guard placed[key] == currentHash else {
                    kept += 1
                    LogStore.shared.log("[portkey-files] \(name): kept the game folder's own \(dest.lastPathComponent)")
                    continue
                }
            }
            do {
                try data.write(to: dest, options: .atomic)
                placed[key] = hash
                copied += 1
            } catch {
                LogStore.shared.log("[portkey-files] \(name): could not write \(dest.path): \(error.localizedDescription)")
            }
        }
        UserDefaults.standard.set(placed, forKey: placedKey)
        LogStore.shared.log("[portkey-files] \(name) -> \(target.path): copied=\(copied) same=\(same) kept=\(kept)")
    }

    /// The folder's file of that name in any case (Windows names ignore case).
    private static func existing(_ name: String, in folder: URL) -> URL? {
        let lower = name.lowercased()
        let names = (try? FileManager.default.contentsOfDirectory(atPath: folder.path)) ?? []
        return names.first { $0.lowercased() == lower }.map { folder.appendingPathComponent($0) }
    }

    private static func sha256(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }
}
