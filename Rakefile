#!/usr/bin/env ruby

# Checks the built site: bundle exec ruby Rakefile
# Links to the live address are checked against ./_site instead.
require 'html-proofer'
HTMLProofer.check_directory("./_site", swap_urls: { %r{^https://mjn2max\.github\.io} => "" }, ignore_status_codes: [403]).run
